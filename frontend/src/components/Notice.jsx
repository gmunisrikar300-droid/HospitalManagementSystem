export default function Notice({ kind = "error", children }) {
  return children ? <div className={`notice ${kind}`} role="alert">{children}</div> : null;
}
