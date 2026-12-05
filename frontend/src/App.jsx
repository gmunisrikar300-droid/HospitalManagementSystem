import { Navigate, Route, Routes } from "react-router-dom";
import ProtectedRoute from "./components/ProtectedRoute";
import AppLayout from "./layouts/AppLayout";
import { HOME, useAuth } from "./context/AuthContext";
import Login from "./pages/Login";
import AdminDashboard from "./pages/admin/AdminDashboard";
import EmployeeManagement from "./pages/admin/EmployeeManagement";
import ReceptionDashboard from "./pages/reception/ReceptionDashboard";
import PatientRegistration from "./pages/reception/PatientRegistration";
import AppointmentBooking from "./pages/reception/AppointmentBooking";
import DoctorDashboard from "./pages/doctor/DoctorDashboard";
import MyPatients from "./pages/doctor/MyPatients";

function Home() {
  const { user, loading } = useAuth();
  if (loading) return null;
  return <Navigate to={user ? HOME[user.role] || "/login" : "/login"} replace />;
}

const guard = (roles, el) => <ProtectedRoute roles={roles}>{el}</ProtectedRoute>;

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route element={guard(null, <AppLayout />)}>
        <Route path="/admin" element={guard(["ADMIN"], <AdminDashboard />)} />
        <Route path="/admin/employees" element={guard(["ADMIN"], <EmployeeManagement />)} />
        <Route path="/reception" element={guard(["RECEPTIONIST", "ADMIN"], <ReceptionDashboard />)} />
        <Route path="/reception/register" element={guard(["RECEPTIONIST", "ADMIN"], <PatientRegistration />)} />
        <Route path="/reception/book" element={guard(["RECEPTIONIST", "ADMIN"], <AppointmentBooking />)} />
        <Route path="/doctor" element={guard(["DOCTOR"], <DoctorDashboard />)} />
        <Route path="/doctor/patients" element={guard(["DOCTOR"], <MyPatients />)} />
      </Route>
      <Route path="*" element={<Home />} />
    </Routes>
  );
}
