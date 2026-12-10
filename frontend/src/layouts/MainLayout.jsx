import { Outlet } from 'react-router-dom';
import Sidebar from '../components/common/Sidebar';
import Navbar from '../components/common/Navbar';
import './MainLayout.css';

export default function MainLayout() {
  return (
    <div className="main-layout">
      <Sidebar />

      <div className="main-layout-content">
        <Navbar />

        <div className="main-layout-page">
          <Outlet />
        </div>
      </div>
    </div>
  );
}
