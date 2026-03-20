import { NavLink, Outlet } from 'react-router-dom';
import { useAppDispatch } from '../../store/hooks';
import { adminLogout } from '../../store/authSlice';
import { useNavigate } from 'react-router-dom';
import styles from './AdminLayout.module.css';

export default function AdminLayout() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();

  const handleLogout = () => {
    dispatch(adminLogout());
    navigate('/admin/login');
  };

  return (
    <div className={styles.layout}>
      <aside className={styles.sidebar}>
        <h2 className={styles.logo}>관리자</h2>
        <nav className={styles.nav}>
          <NavLink to="/admin/dashboard" className={({ isActive }) => `${styles.link} ${isActive ? styles.active : ''}`}>📊 대시보드</NavLink>
          <NavLink to="/admin/tables" className={({ isActive }) => `${styles.link} ${isActive ? styles.active : ''}`}>🪑 테이블 관리</NavLink>
          <NavLink to="/admin/menus" className={({ isActive }) => `${styles.link} ${isActive ? styles.active : ''}`}>📋 메뉴 관리</NavLink>
        </nav>
        <button className={styles.logoutBtn} onClick={handleLogout}>로그아웃</button>
      </aside>
      <main className={styles.main}><Outlet /></main>
    </div>
  );
}
