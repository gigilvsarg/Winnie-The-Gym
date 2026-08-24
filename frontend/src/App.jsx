import { Navigate, Route, Routes } from 'react-router-dom'
import AdminLayout from './layouts/AdminLayout'
import LoginPage from './pages/LoginPage'
import ClasesPage from './pages/admin/ClasesPage'
import PlanesPage from './pages/admin/PlanesPage'
import ReportesPage from './pages/admin/ReportesPage'
import Test from './components/Test'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/admin/planes" replace />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/estado" element={<Test />} />
      <Route path="/admin" element={<AdminLayout />}>
        <Route index element={<Navigate to="/admin/planes" replace />} />
        <Route path="planes" element={<PlanesPage />} />
        <Route path="clases" element={<ClasesPage />} />
        <Route path="reportes" element={<ReportesPage />} />
      </Route>
    </Routes>
  )
}

export default App
