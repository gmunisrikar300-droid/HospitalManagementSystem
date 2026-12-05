"""Appointment business rules. All validation happens server-side, inside a transaction."""
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from accounts.models import EmployeeProfile

from .models import Appointment

MIN_DURATION, MAX_DURATION = 5, 120


def _validate_slot(start, duration):
    if not MIN_DURATION <= duration <= MAX_DURATION:
        raise ValidationError({"duration_minutes": f"Must be between {MIN_DURATION} and {MAX_DURATION}."})
    if start <= timezone.now():
        raise ValidationError({"scheduled_at": "Appointment time must be in the future."})
    local = timezone.localtime(start)
    end_local = local + timedelta(minutes=duration)
    open_h, close_h = settings.CLINIC_OPEN_HOUR, settings.CLINIC_CLOSE_HOUR
    if local.hour < open_h or (end_local.date() != local.date()) or (end_local.hour + end_local.minute / 60) > close_h:
        raise ValidationError({"scheduled_at": f"Clinic hours are {open_h}:00 to {close_h}:00."})


def _lock_doctor(doctor_user, department):
    """Lock the doctor's profile row so concurrent bookings for one doctor are serialised."""
    try:
        profile = EmployeeProfile.objects.select_for_update().get(user=doctor_user)
    except EmployeeProfile.DoesNotExist:
        raise ValidationError({"doctor": "Selected user is not an employee."})
    if profile.role != "DOCTOR":
        raise ValidationError({"doctor": "Selected employee is not a doctor."})
    if not profile.is_active_employee or not doctor_user.is_active:
        raise ValidationError({"doctor": "This doctor is not active."})
    if not department.is_active:
        raise ValidationError({"department": "This department is not active."})
    if not profile.departments.filter(pk=department.pk).exists():
        raise ValidationError({"doctor": "This doctor is not assigned to the selected department."})
    return profile


def _check_conflict(doctor_user, start, duration, exclude_id=None):
    end = start + timedelta(minutes=duration)
    nearby = Appointment.objects.filter(
        doctor=doctor_user,
        status__in=Appointment.ACTIVE,
        scheduled_at__lt=end,
        scheduled_at__gt=start - timedelta(minutes=MAX_DURATION),
    )
    if exclude_id:
        nearby = nearby.exclude(pk=exclude_id)
    for other in nearby:
        if other.scheduled_at + timedelta(minutes=other.duration_minutes) > start:
            raise ValidationError({"scheduled_at": "The doctor already has an appointment in this time slot."})


@transaction.atomic
def book(*, patient, department, doctor, scheduled_at, duration_minutes, reason, booked_by):
    if not patient.is_active:
        raise ValidationError({"patient": "Patient record is not active."})
    _validate_slot(scheduled_at, duration_minutes)
    _lock_doctor(doctor, department)
    _check_conflict(doctor, scheduled_at, duration_minutes)
    return Appointment.objects.create(
        patient=patient, department=department, doctor=doctor, booked_by=booked_by,
        scheduled_at=scheduled_at, duration_minutes=duration_minutes, reason=reason,
    )


@transaction.atomic
def reschedule(appt, *, scheduled_at, duration_minutes=None, doctor=None):
    appt = Appointment.objects.select_for_update().get(pk=appt.pk)
    if appt.status != Appointment.Status.SCHEDULED:
        raise ValidationError({"detail": "Only scheduled appointments can be rescheduled."})
    duration = duration_minutes or appt.duration_minutes
    new_doctor = doctor or appt.doctor
    _validate_slot(scheduled_at, duration)
    _lock_doctor(new_doctor, appt.department)
    _check_conflict(new_doctor, scheduled_at, duration, exclude_id=appt.pk)
    appt.scheduled_at, appt.duration_minutes, appt.doctor = scheduled_at, duration, new_doctor
    appt.save()
    return appt


@transaction.atomic
def cancel(appt, reason=""):
    appt = Appointment.objects.select_for_update().get(pk=appt.pk)
    if appt.status not in (Appointment.Status.SCHEDULED, Appointment.Status.CHECKED_IN):
        raise ValidationError({"detail": "This appointment can no longer be cancelled."})
    appt.status, appt.cancel_reason = Appointment.Status.CANCELLED, reason[:255]
    appt.save()
    return appt


@transaction.atomic
def check_in(appt):
    appt = Appointment.objects.select_for_update().get(pk=appt.pk)
    if appt.status != Appointment.Status.SCHEDULED:
        raise ValidationError({"detail": "Only scheduled appointments can be checked in."})
    if timezone.localdate(appt.scheduled_at) != timezone.localdate():
        raise ValidationError({"detail": "Check-in is only available on the appointment day."})
    count = Appointment.objects.filter(
        doctor=appt.doctor, scheduled_at__date=appt.scheduled_at.date(), queue_number__isnull=False
    ).count()
    appt.status, appt.queue_number = Appointment.Status.CHECKED_IN, count + 1
    appt.save()
    return appt


@transaction.atomic
def doctor_transition(appt, new_status):
    appt = Appointment.objects.select_for_update().get(pk=appt.pk)
    allowed = {
        Appointment.Status.IN_CONSULTATION: (Appointment.Status.CHECKED_IN,),
        Appointment.Status.COMPLETED: (Appointment.Status.IN_CONSULTATION,),
    }
    if appt.status not in allowed[new_status]:
        raise ValidationError({"detail": f"Cannot move from {appt.status} to {new_status}."})
    appt.status = new_status
    appt.save()
    return appt
