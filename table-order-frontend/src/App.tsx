import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { useAppSelector } from './store/hooks';
import CustomerLayout from './pages/customer/CustomerLayout';
import TableLoginPage from './pages/customer/TableLoginPage';
import MenuPage from './pages/customer/MenuPage';
import CartPage from './pages/customer/CartPage';
import OrderConfirmPage from './pages/customer/OrderConfirmPage';
import OrderHistoryPage from './pages/customer/OrderHistoryPage';
import AdminLoginPage from './pages/admin/AdminLoginPage';
import AdminLayout from './pages/admin/AdminLayout';
import DashboardPage from './pages/admin/DashboardPage';
import TableManagePage from './pages/admin/TableManagePage';
import MenuManagePage from './pages/admin/MenuManagePage';

export default function App() {
  const { adminToken, tableToken } = useAppSelector((s) => s.auth);

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to={tableToken ? '/customer/menu' : '/customer/login'} />} />

        {/* Customer */}
        <Route path="/customer/login" element={<TableLoginPage />} />
        <Route path="/customer" element={tableToken ? <CustomerLayout /> : <Navigate to="/customer/login" />}>
          <Route path="menu" element={<MenuPage />} />
          <Route path="cart" element={<CartPage />} />
          <Route path="order-confirm" element={<OrderConfirmPage />} />
          <Route path="orders" element={<OrderHistoryPage />} />
        </Route>

        {/* Admin */}
        <Route path="/admin/login" element={<AdminLoginPage />} />
        <Route path="/admin" element={adminToken ? <AdminLayout /> : <Navigate to="/admin/login" />}>
          <Route index element={<Navigate to="dashboard" />} />
          <Route path="dashboard" element={<DashboardPage />} />
          <Route path="tables" element={<TableManagePage />} />
          <Route path="menus" element={<MenuManagePage />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
