import { useState, useEffect } from 'react';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { adminLogin, signup } from '../../store/authSlice';
import { useNavigate } from 'react-router-dom';
import styles from './AdminLoginPage.module.css';

export default function AdminLoginPage() {
  const dispatch = useAppDispatch();
  const navigate = useNavigate();
  const { loading, error, adminToken } = useAppSelector((s) => s.auth);
  const [isSignup, setIsSignup] = useState(false);
  const [storeName, setStoreName] = useState('');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [signupResult, setSignupResult] = useState<string | null>(null);

  useEffect(() => {
    if (adminToken) navigate('/admin/dashboard', { replace: true });
  }, [adminToken, navigate]);

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    dispatch(adminLogin({ store_name: storeName, password }));
  };

  const handleSignup = async (e: React.FormEvent) => {
    e.preventDefault();
    const result = await dispatch(signup({ store_name: storeName, username, password }));
    if (signup.fulfilled.match(result)) {
      setSignupResult(`매장 "${storeName}" 등록 완료!`);
      setIsSignup(false);
    }
  };

  return (
    <div className={styles.container}>
      <h1 className={styles.title}>관리자 {isSignup ? '회원가입' : '로그인'}</h1>
      {signupResult && <p className={styles.info}>{signupResult}</p>}
      <form onSubmit={isSignup ? handleSignup : handleLogin} className={styles.form}>
        <label className={styles.label}>매장명<input className={styles.input} value={storeName} onChange={(e) => setStoreName(e.target.value)} required /></label>
        {isSignup && (
          <label className={styles.label}>사용자명<input className={styles.input} value={username} onChange={(e) => setUsername(e.target.value)} required /></label>
        )}
        <label className={styles.label}>비밀번호<input className={styles.input} type="password" value={password} onChange={(e) => setPassword(e.target.value)} required /></label>
        {error && <p className={styles.error}>{error}</p>}
        <button className={styles.button} type="submit" disabled={loading}>{loading ? '처리 중...' : isSignup ? '회원가입' : '로그인'}</button>
      </form>
      <button className={styles.toggle} onClick={() => setIsSignup(!isSignup)}>{isSignup ? '로그인으로' : '회원가입'}</button>
    </div>
  );
}
