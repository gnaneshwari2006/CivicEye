import {createContext,useContext,useEffect,useState} from 'react'
import api from '../api'
const AuthContext=createContext(null)
export function AuthProvider({children}){
 const [user,setUser]=useState(null),[loading,setLoading]=useState(true)
 useEffect(()=>{if(localStorage.getItem('civiceye_token'))api.get('/auth/me').then(r=>setUser(r.data.user)).catch(()=>localStorage.removeItem('civiceye_token')).finally(()=>setLoading(false));else setLoading(false)},[])
 const login=async(email,password)=>{const {data}=await api.post('/auth/login',{email,password});localStorage.setItem('civiceye_token',data.access_token);setUser(data.user);return data.user}
 const logout=()=>{localStorage.removeItem('civiceye_token');setUser(null)}
 return <AuthContext.Provider value={{user,loading,login,logout}}>{children}</AuthContext.Provider>
}
export const useAuth=()=>useContext(AuthContext)
