import {useEffect,useState} from 'react'
import api from '../api'
import IssueMap from '../components/IssueMap'
export default function MapPage(){const [items,setItems]=useState([]);useEffect(()=>{api.get('/complaints').then(r=>setItems(r.data.complaints)).catch(()=>{})},[]);return <><div className="page-title"><span className="eyebrow">GEOSPATIAL VIEW</span><h1>Civic issue map</h1><p className="muted">Explore reports by submitted coordinates.</p></div><div className="map-legend panel"><span>Reported issue</span><span>{items.length} visible reports</span></div><IssueMap complaints={items}/></>}
