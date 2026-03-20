import { useEffect, useState } from 'react';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { fetchCategories, fetchMenus } from '../../store/menuSlice';
import api from '../../api/client';
import type { Menu } from '../../types';
import styles from './MenuManagePage.module.css';

export default function MenuManagePage() {
  const dispatch = useAppDispatch();
  const storeId = useAppSelector((s) => s.auth.storeId);
  const { categories, menus } = useAppSelector((s) => s.menu);
  const [catName, setCatName] = useState('');
  const [menuForm, setMenuForm] = useState({ name: '', price: '', description: '', category_id: '' });
  const [editing, setEditing] = useState<string | null>(null);

  useEffect(() => {
    if (storeId) { dispatch(fetchCategories(storeId)); dispatch(fetchMenus(storeId)); }
  }, [dispatch, storeId]);

  const reload = () => { if (storeId) { dispatch(fetchCategories(storeId)); dispatch(fetchMenus(storeId)); } };

  const handleAddCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post(`/stores/${storeId}/categories`, { name: catName, display_order: 0 });
    setCatName(''); reload();
  };

  const handleDeleteCategory = async (id: string) => {
    if (confirm('카테고리를 삭제하시겠습니까? 소속 메뉴는 미분류로 이동됩니다.')) {
      await api.delete(`/categories/${id}`);
      reload();
    }
  };

  const handleAddMenu = async (e: React.FormEvent) => {
    e.preventDefault();
    if (editing) {
      await api.put(`/menus/${editing}`, { name: menuForm.name, price: Number(menuForm.price), description: menuForm.description || null, category_id: menuForm.category_id });
      setEditing(null);
    } else {
      await api.post(`/stores/${storeId}/menus`, { name: menuForm.name, price: Number(menuForm.price), description: menuForm.description || null, category_id: menuForm.category_id });
    }
    setMenuForm({ name: '', price: '', description: '', category_id: '' }); reload();
  };

  const handleEdit = (m: Menu) => {
    setEditing(m.id);
    setMenuForm({ name: m.name, price: String(m.price), description: m.description || '', category_id: m.category_id });
  };

  const handleDelete = async (id: string) => {
    if (confirm('메뉴를 삭제하시겠습니까?')) { await api.delete(`/menus/${id}`); reload(); }
  };

  const handleSoldOut = async (id: string, current: boolean) => {
    await api.patch(`/menus/${id}/sold-out`, { is_sold_out: !current }); reload();
  };

  const handleRecommend = async (id: string, current: boolean) => {
    await api.patch(`/menus/${id}/recommended`, { is_recommended: !current, order: 0 }); reload();
  };

  return (
    <div className={styles.container}>
      <h2 className={styles.title}>메뉴 관리</h2>

      <section className={styles.section}>
        <h3>카테고리</h3>
        <form onSubmit={handleAddCategory} className={styles.row}>
          <input className={styles.input} value={catName} onChange={(e) => setCatName(e.target.value)} placeholder="카테고리명" required />
          <button className={styles.addBtn} type="submit">추가</button>
        </form>
        <div className={styles.catList}>
          {categories.map((c) => (
            <div key={c.id} className={styles.catItem}>
              <span>{c.name}{c.is_default ? ' (기본)' : ''}</span>
              {!c.is_default && <button className={styles.delBtn} onClick={() => handleDeleteCategory(c.id)}>삭제</button>}
            </div>
          ))}
        </div>
      </section>

      <section className={styles.section}>
        <h3>{editing ? '메뉴 수정' : '메뉴 추가'}</h3>
        <form onSubmit={handleAddMenu} className={styles.menuForm}>
          <input className={styles.input} value={menuForm.name} onChange={(e) => setMenuForm({ ...menuForm, name: e.target.value })} placeholder="메뉴명" required />
          <input className={styles.input} type="number" value={menuForm.price} onChange={(e) => setMenuForm({ ...menuForm, price: e.target.value })} placeholder="가격" required min={0} />
          <input className={styles.input} value={menuForm.description} onChange={(e) => setMenuForm({ ...menuForm, description: e.target.value })} placeholder="설명 (선택)" />
          <select className={styles.input} value={menuForm.category_id} onChange={(e) => setMenuForm({ ...menuForm, category_id: e.target.value })} required>
            <option value="">카테고리 선택</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
          <button className={styles.addBtn} type="submit">{editing ? '수정' : '추가'}</button>
          {editing && <button type="button" className={styles.cancelBtn} onClick={() => { setEditing(null); setMenuForm({ name: '', price: '', description: '', category_id: '' }); }}>취소</button>}
        </form>
      </section>

      <section className={styles.section}>
        <h3>메뉴 목록</h3>
        <div className={styles.menuList}>
          {menus.map((m) => (
            <div key={m.id} className={styles.menuItem}>
              <div className={styles.menuInfo}>
                <span className={styles.menuName}>{m.name}</span>
                <span className={styles.menuPrice}>{m.price.toLocaleString()}원</span>
              </div>
              <div className={styles.menuActions}>
                <button className={`${styles.toggleBtn} ${m.is_sold_out ? styles.on : ''}`} onClick={() => handleSoldOut(m.id, m.is_sold_out)}>{m.is_sold_out ? '품절' : '판매중'}</button>
                <button className={`${styles.toggleBtn} ${m.is_recommended ? styles.on : ''}`} onClick={() => handleRecommend(m.id, m.is_recommended)}>{m.is_recommended ? '추천✓' : '추천'}</button>
                <button className={styles.editBtn} onClick={() => handleEdit(m)}>수정</button>
                <button className={styles.delBtn} onClick={() => handleDelete(m.id)}>삭제</button>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
