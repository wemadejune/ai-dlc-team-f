import { useState } from 'react';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { tableAuth } from '../../store/authSlice';
import { useNavigate } from 'react-router-dom';
import styles from './TableLoginPage.module.css';

export default function TableLoginPage() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { loading, error } = useAppSelector((s) => s.auth);
  const [storeId, setStoreId] = useState(localStorage.getItem('store_id') || '');
  const [tableNumber, setTableNumber] = useState(localStorage.getItem('table_number') || '');
  const [password, setPassword] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const result = await dispatch(tableAuth({ store_id: storeId, table_number: Number(tableNumber), password }));
    if (tableAuth.fulfilled.match(result)) {
      navigate('/customer/menu');
    }
  };

  return (
    <div className={styles.container}>
      <h1 className={styles.title}>테이블 설정</h1>
      <form onSubmit={handleSubmit} className={styles.form}>
        <label className={styles.label}>매장 ID
          <input className={styles.input} value={storeId} onChange={(e) => setStoreId(e.target.value)} required />
        </label>
        <label className={styles.label}>테이블 번호
          <input className={styles.input} type="number" value={tableNumber} onChange={(e) => setTableNumber(e.target.value)} required min={1} />
        </label>
        <label className={styles.label}>비밀번호
          <input className={styles.input} type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        {error && <p className={styles.error}>{error}</p>}
        <button className={styles.button} type="submit" disabled={loading}>{loading ? '로그인 중...' : '로그인'}</button>
      </form>
    </div>
  );
}
