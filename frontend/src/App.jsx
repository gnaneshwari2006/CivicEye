import {Navigate,Route,Routes} from 'react-router-dom'
import {useAuth} from './context/AuthContext'
import Layout from './components/Layout'
import ProtectedRoute from './components/ProtectedRoute'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import ReportIssue from './pages/ReportIssue'
import Reports from './pages/Reports'
import MapPage from './pages/MapPage'
import AdminDashboard from './pages/AdminDashboard'
function Home(){const {user,loading}=useAuth();if(loading)return <div className="loading-screen">Loading CivicEye…</div>;return <Navigate to={user?(user.role==='admin'?'/admin':'/dashboard'):'/login'} replace/>}
export default function App(){return <Routes><Route path="/" element={<Home/>}/><Route path="/login" element={<Login/>}/><Route path="/register" element={<Register/>}/><Route element={<ProtectedRoute><Layout/></ProtectedRoute>}><Route path="/dashboard" element={<Dashboard/>}/><Route path="/report" element={<ReportIssue/>}/><Route path="/reports" element={<Reports/>}/><Route path="/map" element={<MapPage/>}/><Route path="/admin" element={<ProtectedRoute role="admin"><AdminDashboard/></ProtectedRoute>}/></Route><Route path="*" element={<Home/>}/></Routes>}
