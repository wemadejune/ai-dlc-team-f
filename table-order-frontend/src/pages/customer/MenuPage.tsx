import { useEffect, useState } from 'react';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { fetchCategories, fetchMenus } from '../../store/menuSlice';
import { addToCart } from '../../store/cartSlice';
import styles from './MenuPage.module.css';

export default function MenuPage() {
  const dispatch = useAppDispatch();
  const { categories, menus, loading } = useAppSelector((s) => s.menu);
  const storeId = useAppSelector((s) => s.auth.storeId);
  const [activeCat, setActiveCat] = useState<string | null>(null);

  useEffect(() => {
    if (storeId) {
      dispatch(fetchCategories(storeId));
      dispatch(fetchMenus(storeId));
    }
  }, [dispatch, storeId]);

  const recommended = menus.filter((m) => m.is_recommended);
  const filtered = activeCat ? menus.filter((m) => m.category_id === activeCat) : menus;

  const handleAdd = (m: typeof menus[0]) => {
    if (m.is_sold_out) return;
    dispatch(addToCart({ menu_id: m.id, menu_name: m.name, price: m.price, quantity: 1, image_path: m.image_path }));
  };

  if (loading) return <div className={styles.loading}>로딩 중...</div>;

  return (
    <div className={styles.container}>
      {recommended.length > 0 && (
        <section className={styles.section}>
          <h2 className={styles.sectionTitle}>추천 메뉴</h2>
          <div className={styles.grid}>
            {recommended.map((m) => (
              <div key={m.id} className={`${styles.card} ${m.is_sold_out ? styles.soldOut : ''}`} onClick={() => handleAdd(m)}>
                {m.image_path && <img src={`/${m.image_path}`} alt={m.name} className={styles.image} />}
                <div className={styles.info}>
                  <span className={styles.name}>{m.name}</span>
                  <span className={styles.price}>{m.price.toLocaleString()}원</span>
                </div>
                {m.is_sold_out && <div className={styles.soldOutBadge}>품절</div>}
              </div>
            ))}
          </div>
        </section>
      )}

      <div className={styles.tabs}>
        <button className={`${styles.tab} ${!activeCat ? styles.activeTab : ''}`} onClick={() => setActiveCat(null)}>전체</button>
        {categories.map((c) => (
          <button key={c.id} className={`${styles.tab} ${activeCat === c.id ? styles.activeTab : ''}`} onClick={() => setActiveCat(c.id)}>{c.name}</button>
        ))}
      </div>

      <div className={styles.grid}>
        {filtered.map((m) => (
          <div key={m.id} className={`${styles.card} ${m.is_sold_out ? styles.soldOut : ''}`} onClick={() => handleAdd(m)}>
            {m.image_path && <img src={`/${m.image_path}`} alt={m.name} className={styles.image} />}
            <div className={styles.info}>
              <span className={styles.name}>{m.name}</span>
              {m.description && <span className={styles.desc}>{m.description}</span>}
              <span className={styles.price}>{m.price.toLocaleString()}원</span>
            </div>
            {m.is_sold_out && <div className={styles.soldOutBadge}>품절</div>}
          </div>
        ))}
      </div>
    </div>
  );
}
