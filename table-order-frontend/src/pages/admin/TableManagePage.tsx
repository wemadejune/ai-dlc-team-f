import { useEffect, useState } from 'react';
import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { fetchTables, setupTable, endSession, moveTable } from '../../store/tableSlice';
import styles from './TableManagePage.module.css';

export default function TableManagePage() {
  const dispatch = useAppDispatch();
  const storeId = useAppSelector((s) => s.auth.storeId);
  const { tables } = useAppSelector((s) => s.table);
  const [tableNum, setTableNum] = useState('');
  const [tablePw, setTablePw] = useState('');

  useEffect(() => { if (storeId) dispatch(fetchTables(storeId)); }, [dispatch, storeId]);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!storeId) return;
    await dispatch(setupTable({ storeId, table_number: Number(tableNum), password: tablePw }));
    setTableNum(''); setTablePw('');
  };

  const handleEnd = (tableId: string) => {
    if (confirm('이용 완료 처리하시겠습니까?')) dispatch(endSession(tableId));
  };

  const handleMove = (tableId: string) => {
    const target = prompt('이동할 테이블 번호를 입력하세요');
    if (!target) return;
    const targetTable = tables.find((t) => t.table_number === Number(target));
    if (targetTable) dispatch(moveTable({ tableId, toTableId: targetTable.id }));
    else alert('해당 테이블을 찾을 수 없습니다');
  };

  return (
    <div className={styles.container}>
      <h2 className={styles.title}>테이블 관리</h2>
      <form onSubmit={handleAdd} className={styles.addForm}>
        <input className={styles.input} type="number" placeholder="테이블 번호" value={tableNum} onChange={(e) => setTableNum(e.target.value)} required min={1} />
        <input className={styles.input} type="password" placeholder="비밀번호" value={tablePw} onChange={(e) => setTablePw(e.target.value)} required />
        <button className={styles.addBtn} type="submit">추가</button>
      </form>
      <div className={styles.list}>
        {tables.map((t) => (
          <div key={t.id} className={styles.card}>
            <span className={styles.num}>테이블 {t.table_number}</span>
            <span className={t.current_session_id ? styles.active : styles.inactive}>{t.current_session_id ? '사용중' : '비어있음'}</span>
            {t.current_session_id && (
              <div className={styles.actions}>
                <button className={styles.actionBtn} onClick={() => handleEnd(t.id)}>이용완료</button>
                <button className={styles.actionBtn} onClick={() => handleMove(t.id)}>이동</button>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
