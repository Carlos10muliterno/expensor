import React, { useEffect, useMemo, useReducer, useState } from "react";
import {
  initializeApp,
  getApps,
  getApp
} from "firebase/app";
import {
  getAuth,
  onAuthStateChanged,
  signInWithCustomToken,
  signInAnonymously
} from "firebase/auth";
import {
  getFirestore,
  doc,
  setDoc,
  getDoc,
  onSnapshot,
  collection,
  addDoc,
  updateDoc,
  query,
  orderBy
} from "firebase/firestore";
import {
  Home,
  PieChart,
  Wallet,
  Users,
  Globe,
  Plus,
  Check,
  Pencil,
  Trash2,
  ChevronLeft
} from "lucide-react";

// TRANSLATIONS
const TRANSLATIONS = {
  en: {
    dashboard: "Dashboard",
    portfolio: "Portfolio",
    budget: "Budget",
    sharedFinances: "Shared",
    loading: "Loading...",
    userId: "User ID",
    netWorth: "Net Worth",
    cashFlow: "Net Cash Flow",
    youOwe: "You Owe",
    owedToYou: "Owed to You",
    quickLinks: "Quick Links",
    goPortfolio: "Portfolio",
    goBudget: "Budget",
    goShared: "Shared",
    language: "Language",
    english: "English",
    spanish: "Español",
    assets: "Assets",
    liabilities: "Liabilities",
    savings: "Savings",
    equities: "Equities",
    mortgage: "Mortgage",
    debt: "Debt",
    save: "Save",
    netWorthBreakdown: "Assets Breakdown",
    expenses: "Monthly Expenses",
    addCategory: "Add Category",
    category: "Category",
    budgeted: "Budgeted",
    spent: "Spent",
    remaining: "Remaining",
    actions: "Actions",
    topOverspends: "Top Overspends",
    groupName: "Group Name",
    createGroup: "Create Group",
    activeGroups: "Active Groups",
    members: "Members (comma-separated)",
    addMemberHint: "Enter member IDs/names separated by commas",
    manage: "Manage",
    back: "Back",
    addExpense: "Add Expense",
    description: "Description",
    amount: "Amount",
    paidBy: "Paid By (User ID)",
    splitAmong: "Split Among (comma-separated User IDs)",
    settlement: "Settlement",
  },
  es: {
    dashboard: "Panel de Control",
    portfolio: "Portafolio",
    budget: "Presupuesto",
    sharedFinances: "Compartido",
    loading: "Cargando...",
    userId: "ID de Usuario",
    netWorth: "Patrimonio Neto",
    cashFlow: "Flujo Neto",
    youOwe: "Debes",
    owedToYou: "Te deben",
    quickLinks: "Accesos rápidos",
    goPortfolio: "Portafolio",
    goBudget: "Presupuesto",
    goShared: "Compartido",
    language: "Idioma",
    english: "Inglés",
    spanish: "Español",
    assets: "Activos",
    liabilities: "Pasivos",
    savings: "Ahorros",
    equities: "Acciones",
    mortgage: "Hipoteca",
    debt: "Deuda",
    save: "Guardar",
    netWorthBreakdown: "Desglose de Activos",
    expenses: "Gastos Mensuales",
    addCategory: "Agregar Categoría",
    category: "Categoría",
    budgeted: "Presupuesto",
    spent: "Gastado",
    remaining: "Restante",
    actions: "Acciones",
    topOverspends: "Más sobre-gastados",
    groupName: "Nombre del Grupo",
    createGroup: "Crear Grupo",
    activeGroups: "Grupos Activos",
    members: "Miembros (separados por comas)",
    addMemberHint: "Ingrese IDs/nombres separados por comas",
    manage: "Gestionar",
    back: "Atrás",
    addExpense: "Añadir Gasto",
    description: "Descripción",
    amount: "Monto",
    paidBy: "Pagado Por (ID)",
    splitAmong: "Dividir Entre (IDs separados por comas)",
    settlement: "Liquidación",
  },
};

const View = {
  DASHBOARD: "DASHBOARD",
  PORTFOLIO: "PORTFOLIO",
  BUDGET: "BUDGET",
  SHARED: "SHARED",
};

// Global state
const initialState = {
  appId: typeof window !== "undefined" && window.__app_id ? window.__app_id : "local",
  lang: "en",
  user: null,
  userId: null,
  portfolio: { assets: { savings: 0, equities: 0 }, liabilities: { mortgage: 0, debt: 0 } },
  expenses: [],
  sharedGroups: [],
  loading: true,
};

function reducer(state, action) {
  switch (action.type) {
    case "SET_LANG":
      return { ...state, lang: action.lang };
    case "SET_USER":
      return { ...state, user: action.user, userId: action.userId };
    case "SET_LOADING":
      return { ...state, loading: action.loading };
    case "SET_PORTFOLIO":
      return { ...state, portfolio: action.portfolio };
    case "SET_EXPENSES":
      return { ...state, expenses: action.expenses };
    case "SET_SHARED_GROUPS":
      return { ...state, sharedGroups: action.groups };
    default:
      return state;
  }
}

function formatCurrency(value) {
  if (!isFinite(value)) return "$0";
  try {
    return new Intl.NumberFormat(undefined, { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(value);
  } catch {
    return `$${Math.round(value)}`;
  }
}

function computeNetWorth(portfolio) {
  const assetsTotal = Number(portfolio?.assets?.savings || 0) + Number(portfolio?.assets?.equities || 0);
  const liabilitiesTotal = Number(portfolio?.liabilities?.mortgage || 0) + Number(portfolio?.liabilities?.debt || 0);
  return { assetsTotal, liabilitiesTotal, netWorth: assetsTotal - liabilitiesTotal };
}

function computeBudgetSummaries(expenses) {
  let totalBudgeted = 0;
  let totalSpent = 0;
  const items = (expenses || []).map((e) => {
    const budgeted = Number(e.budgetedAmount || e.budget || 0);
    const spent = Number(e.spentAmount || e.spent || 0);
    totalBudgeted += budgeted;
    totalSpent += spent;
    return {
      id: e.id,
      categoryName: e.categoryName || e.category || "",
      budgetedAmount: budgeted,
      spentAmount: spent,
      remaining: budgeted - spent,
    };
  });
  const overspends = [...items]
    .sort((a, b) => (b.spentAmount - b.budgetedAmount) - (a.spentAmount - a.budgetedAmount))
    .slice(0, 3);
  return { items, totalBudgeted, totalSpent, overspends };
}

function computeSharedOwedTotals(groups, currentUserId) {
  let youOwe = 0;
  let owedToYou = 0;
  for (const g of groups || []) {
    const expenses = g.expenses || [];
    for (const ex of expenses) {
      const amount = Number(ex.amount || 0);
      const members = Array.isArray(ex.splitAmongUserIds) ? ex.splitAmongUserIds : [];
      if (!amount || !members.length) continue;
      const share = amount / members.length;
      const payer = ex.paidByUserId;
      if (payer === currentUserId) {
        for (const m of members) {
          if (m !== currentUserId) owedToYou += share;
        }
      } else {
        if (members.includes(currentUserId)) youOwe += share;
      }
    }
  }
  return { youOwe, owedToYou };
}

// Simple SVG Pie Chart (two-slice for Savings vs Equities)
function PieChartTwoSlice({ a, b }) {
  const total = Math.max(0.00001, a + b);
  const aAngle = (a / total) * 360;
  const largeArcA = aAngle > 180 ? 1 : 0;
  const radians = (deg) => (deg * Math.PI) / 180;
  const endpoint = (angle) => [50 + 50 * Math.cos(radians(angle - 90)), 50 + 50 * Math.sin(radians(angle - 90))];
  const [ax, ay] = endpoint(aAngle);
  return (
    <svg viewBox="0 0 100 100" className="w-full h-full">
      <circle cx="50" cy="50" r="50" className="fill-gray-800" />
      {/* Slice A */}
      <path
        d={`M50,50 L50,0 A50,50 0 ${largeArcA} 1 ${ax},${ay} z`}
        className="fill-emerald-500"
      />
      {/* Slice B (remaining) */}
      <path
        d={`M50,50 L${ax},${ay} A50,50 0 ${aAngle > 180 ? 0 : 1} 1 50,0 z`}
        className="fill-sky-500"
      />
    </svg>
  );
}

export default function App() {
  const [state, dispatch] = useReducer(reducer, initialState);
  const [view, setView] = useState(View.DASHBOARD);
  const t = TRANSLATIONS[state.lang] || TRANSLATIONS.en;
  const [dbRefsReady, setDbRefsReady] = useState(false);
  const [selectedGroupId, setSelectedGroupId] = useState(null);

  // Firebase init
  const firebaseApp = useMemo(() => {
    const cfg = (typeof window !== "undefined" && window.__firebase_config) || null;
    if (getApps().length) return getApp();
    if (!cfg) return initializeApp({ projectId: "expensor-local" });
    return initializeApp(cfg);
  }, []);

  const auth = useMemo(() => getAuth(firebaseApp), [firebaseApp]);
  const db = useMemo(() => getFirestore(firebaseApp), [firebaseApp]);

  // Auth on mount
  useEffect(() => {
    let unsub = () => {};
    (async () => {
      try {
        const initialToken = typeof window !== "undefined" ? window.__initial_auth_token : undefined;
        if (initialToken) {
          await signInWithCustomToken(auth, initialToken);
        } else {
          await signInAnonymously(auth);
        }
      } catch (e) {
        // Fallback anonymous if custom token fails
        try { await signInAnonymously(auth); } catch {}
      }
      unsub = onAuthStateChanged(auth, (user) => {
        if (user) {
          const userId = user.uid || (typeof crypto !== "undefined" && crypto.randomUUID ? crypto.randomUUID() : `anon_${Date.now()}`);
          dispatch({ type: "SET_USER", user, userId });
        }
      });
    })();
    return () => unsub && unsub();
  }, [auth]);

  // Firestore listeners once userId ready
  useEffect(() => {
    if (!state.userId) return;
    const appId = state.appId;
    // Portfolio doc
    const portfolioRef = doc(db, `artifacts/${appId}/users/${state.userId}/data/portfolio`);
    const unsubPortfolio = onSnapshot(portfolioRef, (snap) => {
      const data = snap.exists() ? snap.data() : {};
      const safe = {
        assets: { savings: Number(data?.assets?.savings || 0), equities: Number(data?.assets?.equities || 0) },
        liabilities: { mortgage: Number(data?.liabilities?.mortgage || 0), debt: Number(data?.liabilities?.debt || 0) },
      };
      dispatch({ type: "SET_PORTFOLIO", portfolio: safe });
      setDbRefsReady(true);
    });

    // Expenses collection
    const expensesRef = collection(db, `artifacts/${appId}/users/${state.userId}/data/expenses`);
    const unsubExpenses = onSnapshot(query(expensesRef, orderBy("category", "asc")), (snap) => {
      const rows = snap.docs.map((d) => ({ id: d.id, ...d.data() }));
      dispatch({ type: "SET_EXPENSES", expenses: rows });
    });

    // Shared groups collection (public)
    const groupsRef = collection(db, `artifacts/${appId}/public/data/shared_groups`);
    const unsubGroups = onSnapshot(groupsRef, (snap) => {
      const rows = snap.docs.map((d) => ({ id: d.id, ...d.data() }));
      dispatch({ type: "SET_SHARED_GROUPS", groups: rows });
    });

    dispatch({ type: "SET_LOADING", loading: false });

    return () => {
      unsubPortfolio();
      unsubExpenses();
      unsubGroups();
    };
  }, [db, state.userId, state.appId]);

  // Actions
  const savePortfolio = async (next) => {
    if (!state.userId) return;
    const appId = state.appId;
    const ref = doc(db, `artifacts/${appId}/users/${state.userId}/data/portfolio`);
    const payload = {
      assets: { savings: Number(next.assets.savings || 0), equities: Number(next.assets.equities || 0) },
      liabilities: { mortgage: Number(next.liabilities.mortgage || 0), debt: Number(next.liabilities.debt || 0) },
    };
    await setDoc(ref, payload, { merge: true });
  };

  const addOrUpdateExpense = async (row) => {
    const appId = state.appId;
    const expensesRef = collection(db, `artifacts/${appId}/users/${state.userId}/data/expenses`);
    if (row.id) {
      const ref = doc(db, `artifacts/${appId}/users/${state.userId}/data/expenses/${row.id}`);
      await updateDoc(ref, {
        category: row.categoryName,
        categoryName: row.categoryName,
        budgetedAmount: Number(row.budgetedAmount || 0),
        spentAmount: Number(row.spentAmount || 0),
      });
    } else {
      await addDoc(expensesRef, {
        category: row.categoryName,
        categoryName: row.categoryName,
        budgetedAmount: Number(row.budgetedAmount || 0),
        spentAmount: Number(row.spentAmount || 0),
      });
    }
  };

  const createGroup = async (name, membersCsv) => {
    const members = (membersCsv || "").split(",").map((s) => s.trim()).filter(Boolean);
    const ref = collection(db, `artifacts/${state.appId}/public/data/shared_groups`);
    await addDoc(ref, { name, members, expenses: [] });
  };

  const addGroupExpense = async (groupId, expense) => {
    const ref = doc(db, `artifacts/${state.appId}/public/data/shared_groups/${groupId}`);
    const snap = await getDoc(ref);
    const data = snap.exists() ? snap.data() : { expenses: [] };
    const next = {
      description: expense.description || "",
      amount: Number(expense.amount || 0),
      paidByUserId: expense.paidByUserId || state.userId,
      splitAmongUserIds: (expense.splitAmongUserIds || []).filter(Boolean),
      createdAt: Date.now(),
    };
    await setDoc(ref, { ...data, expenses: [...(data.expenses || []), next] }, { merge: true });
  };

  // Derived values
  const { assetsTotal, liabilitiesTotal, netWorth } = useMemo(() => computeNetWorth(state.portfolio), [state.portfolio]);
  const budget = useMemo(() => computeBudgetSummaries(state.expenses), [state.expenses]);
  const { youOwe, owedToYou } = useMemo(() => computeSharedOwedTotals(state.sharedGroups, state.userId), [state.sharedGroups, state.userId]);

  // Cash flow: interpret as Savings (portfolio.assets.savings) - total monthly spent
  const netCashFlow = useMemo(() => (Number(state.portfolio?.assets?.savings || 0) - Number(budget.totalSpent || 0)), [state.portfolio, budget.totalSpent]);

  // UI Components
  const Card = ({ children, className = "" }) => (
    <div className={`bg-gray-800/80 border border-gray-700 rounded-xl p-4 shadow-md ${className}`}>{children}</div>
  );

  const Header = () => (
    <div className="px-4 pt-4 pb-2 sticky top-0 bg-gray-900 z-10">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Globe className="w-5 h-5 text-gray-400" />
          <span className="text-sm text-gray-400">{t.language}</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            className={`px-3 py-1 rounded-lg text-sm ${state.lang === "en" ? "bg-gray-700 text-white" : "bg-gray-800 text-gray-300"}`}
            onClick={() => dispatch({ type: "SET_LANG", lang: "en" })}
          >
            {t.english}
          </button>
          <button
            className={`px-3 py-1 rounded-lg text-sm ${state.lang === "es" ? "bg-gray-700 text-white" : "bg-gray-800 text-gray-300"}`}
            onClick={() => dispatch({ type: "SET_LANG", lang: "es" })}
          >
            {t.spanish}
          </button>
        </div>
      </div>
    </div>
  );

  const Dashboard = () => (
    <div className="p-4 pb-24 space-y-4">
      <Card>
        <div className="text-xs text-gray-400">{t.userId}</div>
        <div className="font-mono text-sm break-all text-gray-200">{state.userId || "-"}</div>
      </Card>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Card>
          <div className="flex items-center justify-between">
            <div className="text-gray-400 text-sm">{t.netWorth}</div>
            <PieChart className="w-4 h-4 text-gray-500" />
          </div>
          <div className="text-3xl font-semibold mt-2">{formatCurrency(netWorth)}</div>
          <div className="text-xs text-gray-400 mt-1">
            {t.assets}: {formatCurrency(assetsTotal)} · {t.liabilities}: {formatCurrency(liabilitiesTotal)}
          </div>
        </Card>
        <Card>
          <div className="flex items-center justify-between">
            <div className="text-gray-400 text-sm">{t.cashFlow}</div>
            <Wallet className="w-4 h-4 text-gray-500" />
          </div>
          <div className={`text-3xl font-semibold mt-2 ${netCashFlow >= 0 ? "text-emerald-400" : "text-rose-400"}`}>{formatCurrency(netCashFlow)}</div>
          <div className="text-xs text-gray-400 mt-1">
            {t.spent}: {formatCurrency(budget.totalSpent)}
          </div>
        </Card>
      </div>
      <Card>
        <div className="flex items-center justify-between">
          <div className="text-gray-400 text-sm">{t.sharedFinances}</div>
          <Users className="w-4 h-4 text-gray-500" />
        </div>
        <div className="mt-2 grid grid-cols-2 gap-4">
          <div>
            <div className="text-xs text-gray-400">{t.youOwe}</div>
            <div className="text-2xl font-semibold text-rose-400">{formatCurrency(youOwe)}</div>
          </div>
          <div>
            <div className="text-xs text-gray-400">{t.owedToYou}</div>
            <div className="text-2xl font-semibold text-emerald-400">{formatCurrency(owedToYou)}</div>
          </div>
        </div>
      </Card>
      <Card>
        <div className="text-gray-300 mb-3 font-medium">{t.quickLinks}</div>
        <div className="flex flex-wrap gap-2">
          <button onClick={() => setView(View.PORTFOLIO)} className="px-3 py-2 rounded-lg bg-gray-700 hover:bg-gray-600 transition text-sm">{t.goPortfolio}</button>
          <button onClick={() => setView(View.BUDGET)} className="px-3 py-2 rounded-lg bg-gray-700 hover:bg-gray-600 transition text-sm">{t.goBudget}</button>
          <button onClick={() => setView(View.SHARED)} className="px-3 py-2 rounded-lg bg-gray-700 hover:bg-gray-600 transition text-sm">{t.goShared}</button>
        </div>
      </Card>
    </div>
  );

  const Portfolio = () => {
    const [form, setForm] = useState({
      assets: { savings: state.portfolio.assets.savings, equities: state.portfolio.assets.equities },
      liabilities: { mortgage: state.portfolio.liabilities.mortgage, debt: state.portfolio.liabilities.debt },
    });
    useEffect(() => {
      setForm({
        assets: { savings: state.portfolio.assets.savings, equities: state.portfolio.assets.equities },
        liabilities: { mortgage: state.portfolio.liabilities.mortgage, debt: state.portfolio.liabilities.debt },
      });
    }, [state.portfolio]);
    const a = Number(form.assets.savings || 0);
    const b = Number(form.assets.equities || 0);
    return (
      <div className="p-4 pb-24 space-y-4">
        <Card>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <div className="text-gray-300 font-medium mb-2">{t.assets}</div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-xs text-gray-400">{t.savings}</label>
                  <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100"
                    value={form.assets.savings}
                    onChange={(e) => setForm((s) => ({ ...s, assets: { ...s.assets, savings: Number(e.target.value) } }))}
                  />
                </div>
                <div>
                  <label className="text-xs text-gray-400">{t.equities}</label>
                  <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100"
                    value={form.assets.equities}
                    onChange={(e) => setForm((s) => ({ ...s, assets: { ...s.assets, equities: Number(e.target.value) } }))}
                  />
                </div>
              </div>
              <div className="text-gray-300 font-medium mt-4 mb-2">{t.liabilities}</div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="text-xs text-gray-400">{t.mortgage}</label>
                  <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100"
                    value={form.liabilities.mortgage}
                    onChange={(e) => setForm((s) => ({ ...s, liabilities: { ...s.liabilities, mortgage: Number(e.target.value) } }))}
                  />
                </div>
                <div>
                  <label className="text-xs text-gray-400">{t.debt}</label>
                  <input type="number" className="w-full mt-1 bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100"
                    value={form.liabilities.debt}
                    onChange={(e) => setForm((s) => ({ ...s, liabilities: { ...s.liabilities, debt: Number(e.target.value) } }))}
                  />
                </div>
              </div>
              <button onClick={() => savePortfolio(form)} className="mt-4 inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white">
                <Check className="w-4 h-4" /> {t.save}
              </button>
            </div>
            <div>
              <div className="text-gray-300 font-medium mb-2">{t.netWorthBreakdown}</div>
              <div className="w-full aspect-square max-w-xs mx-auto">
                <PieChartTwoSlice a={a} b={b} />
              </div>
              <div className="flex justify-center gap-6 mt-3 text-sm">
                <div className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-emerald-500 inline-block" />{t.savings}</div>
                <div className="flex items-center gap-2"><span className="w-3 h-3 rounded-full bg-sky-500 inline-block" />{t.equities}</div>
              </div>
            </div>
          </div>
        </Card>
      </div>
    );
  };

  const Budget = () => {
    const [row, setRow] = useState({ categoryName: "", budgetedAmount: "", spentAmount: "" });
    return (
      <div className="p-4 pb-24 space-y-4">
        <Card>
          <div className="text-gray-300 font-medium mb-3">{t.expenses}</div>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <input placeholder={t.category} className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100" value={row.categoryName}
              onChange={(e) => setRow((s) => ({ ...s, categoryName: e.target.value }))}
            />
            <input type="number" placeholder={t.budgeted} className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100" value={row.budgetedAmount}
              onChange={(e) => setRow((s) => ({ ...s, budgetedAmount: Number(e.target.value) }))}
            />
            <input type="number" placeholder={t.spent} className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100" value={row.spentAmount}
              onChange={(e) => setRow((s) => ({ ...s, spentAmount: Number(e.target.value) }))}
            />
            <button onClick={() => { if (row.categoryName) { addOrUpdateExpense(row); setRow({ categoryName: "", budgetedAmount: "", spentAmount: "" }); } }}
              className="inline-flex items-center justify-center gap-2 rounded-lg bg-sky-600 hover:bg-sky-500 text-white px-4">
              <Plus className="w-4 h-4" /> {t.addCategory}
            </button>
          </div>
        </Card>
        <Card>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-left text-gray-400">
                <tr>
                  <th className="py-2 pr-4">{t.category}</th>
                  <th className="py-2 pr-4">{t.budgeted}</th>
                  <th className="py-2 pr-4">{t.spent}</th>
                  <th className="py-2 pr-4">{t.remaining}</th>
                  <th className="py-2 pr-4">{t.actions}</th>
                </tr>
              </thead>
              <tbody>
                {budget.items.map((it) => (
                  <tr key={it.id || it.categoryName} className="border-t border-gray-700">
                    <td className="py-2 pr-4 text-gray-200">{it.categoryName}</td>
                    <td className="py-2 pr-4">{formatCurrency(it.budgetedAmount)}</td>
                    <td className={`py-2 pr-4 ${it.spentAmount > it.budgetedAmount ? "text-rose-400" : ""}`}>{formatCurrency(it.spentAmount)}</td>
                    <td className="py-2 pr-4">{formatCurrency(it.remaining)}</td>
                    <td className="py-2 pr-4">
                      <button
                        className="inline-flex items-center gap-1 px-2 py-1 rounded bg-gray-700 hover:bg-gray-600 text-xs mr-2"
                        onClick={() => setRow({ id: it.id, categoryName: it.categoryName, budgetedAmount: it.budgetedAmount, spentAmount: it.spentAmount })}
                      >
                        <Pencil className="w-3 h-3" />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
        <Card>
          <div className="text-gray-300 font-medium mb-2">{t.topOverspends}</div>
          <div className="space-y-3">
            {budget.overspends.map((o) => {
              const pct = Math.min(100, Math.round((o.spentAmount / Math.max(1, o.budgetedAmount)) * 100));
              return (
                <div key={o.id || o.categoryName}>
                  <div className="flex justify-between text-sm text-gray-300">
                    <div>{o.categoryName}</div>
                    <div>{formatCurrency(o.spentAmount)} / {formatCurrency(o.budgetedAmount)}</div>
                  </div>
                  <div className="w-full h-2 bg-gray-700 rounded mt-1">
                    <div className={`h-2 rounded ${pct > 100 ? "bg-rose-500" : "bg-emerald-500"}`} style={{ width: `${Math.min(100, pct)}%` }} />
                  </div>
                </div>
              );
            })}
          </div>
        </Card>
      </div>
    );
  };

  const Shared = () => {
    const [name, setName] = useState("");
    const [membersCsv, setMembersCsv] = useState("");
    const [expenseForm, setExpenseForm] = useState({ description: "", amount: "", paidByUserId: state.userId, splitCsv: "" });
    const selectedGroup = state.sharedGroups.find((g) => g.id === selectedGroupId);
    const settlementMap = useMemo(() => {
      const map = {};
      if (!selectedGroup) return map;
      for (const ex of selectedGroup.expenses || []) {
        const members = Array.isArray(ex.splitAmongUserIds) ? ex.splitAmongUserIds : [];
        if (!members.length || !ex.amount) continue;
        const share = Number(ex.amount) / members.length;
        for (const m of members) {
          if (m === ex.paidByUserId) continue;
          const key = `${m}=>${ex.paidByUserId}`;
          map[key] = (map[key] || 0) + share;
        }
      }
      return map;
    }, [selectedGroup]);

    return (
      <div className="p-4 pb-24 space-y-4">
        {!selectedGroup && (
          <>
            <Card>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                <input placeholder={t.groupName} className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100" value={name} onChange={(e) => setName(e.target.value)} />
                <input placeholder={t.members} title={t.addMemberHint} className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100" value={membersCsv} onChange={(e) => setMembersCsv(e.target.value)} />
                <button onClick={() => { if (name) { createGroup(name, membersCsv); setName(""); setMembersCsv(""); } }} className="inline-flex items-center justify-center gap-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white px-4">
                  <Plus className="w-4 h-4" /> {t.createGroup}
                </button>
              </div>
            </Card>
            <Card>
              <div className="text-gray-300 font-medium mb-3">{t.activeGroups}</div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {state.sharedGroups.map((g) => (
                  <div key={g.id} className="bg-gray-900 border border-gray-700 rounded-lg p-3">
                    <div className="text-gray-200 font-medium">{g.name}</div>
                    <div className="text-xs text-gray-400 mt-1">{(g.members || []).join(", ")}</div>
                    <button onClick={() => setSelectedGroupId(g.id)} className="mt-3 inline-flex items-center gap-2 px-3 py-1.5 rounded bg-gray-700 hover:bg-gray-600 text-sm">
                      {t.manage}
                    </button>
                  </div>
                ))}
              </div>
            </Card>
          </>
        )}
        {selectedGroup && (
          <>
            <div className="flex items-center gap-2">
              <button onClick={() => setSelectedGroupId(null)} className="inline-flex items-center gap-2 px-3 py-1.5 rounded bg-gray-800 hover:bg-gray-700 text-sm">
                <ChevronLeft className="w-4 h-4" /> {t.back}
              </button>
              <div className="text-gray-300 text-lg font-medium">{selectedGroup.name}</div>
            </div>
            <Card>
              <div className="text-gray-300 font-medium mb-2">{t.members}</div>
              <div className="text-sm text-gray-300">{(selectedGroup.members || []).join(", ")}</div>
            </Card>
            <Card>
              <div className="text-gray-300 font-medium mb-2">{t.addExpense}</div>
              <div className="grid grid-cols-1 md:grid-cols-5 gap-3">
                <input placeholder={t.description} className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100" value={expenseForm.description} onChange={(e) => setExpenseForm((s) => ({ ...s, description: e.target.value }))} />
                <input type="number" placeholder={t.amount} className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100" value={expenseForm.amount} onChange={(e) => setExpenseForm((s) => ({ ...s, amount: Number(e.target.value) }))} />
                <input placeholder={t.paidBy} className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100" value={expenseForm.paidByUserId} onChange={(e) => setExpenseForm((s) => ({ ...s, paidByUserId: e.target.value }))} />
                <input placeholder={t.splitAmong} className="bg-gray-900 border border-gray-700 rounded-lg px-3 py-2 text-gray-100" value={expenseForm.splitCsv} onChange={(e) => setExpenseForm((s) => ({ ...s, splitCsv: e.target.value }))} />
                <button onClick={() => {
                  const splitAmongUserIds = (expenseForm.splitCsv || "").split(",").map((s) => s.trim()).filter(Boolean);
                  if (!expenseForm.description || !expenseForm.amount || !expenseForm.paidByUserId || !splitAmongUserIds.length) return;
                  addGroupExpense(selectedGroup.id, { description: expenseForm.description, amount: expenseForm.amount, paidByUserId: expenseForm.paidByUserId, splitAmongUserIds });
                  setExpenseForm({ description: "", amount: "", paidByUserId: state.userId, splitCsv: "" });
                }} className="inline-flex items-center justify-center gap-2 rounded-lg bg-sky-600 hover:bg-sky-500 text-white px-4">
                  <Plus className="w-4 h-4" /> {t.addExpense}
                </button>
              </div>
            </Card>
            <Card>
              <div className="text-gray-300 font-medium mb-2">{t.settlement}</div>
              <div className="space-y-2 text-sm">
                {Object.keys(settlementMap).length === 0 && (
                  <div className="text-gray-400">-</div>
                )}
                {Object.entries(settlementMap).map(([k, v]) => {
                  const [from, to] = k.split("=>");
                  return (
                    <div key={k} className="flex justify-between">
                      <div className="text-gray-300">{from} → {to}</div>
                      <div className="text-gray-200">{formatCurrency(v)}</div>
                    </div>
                  );
                })}
              </div>
            </Card>
          </>
        )}
      </div>
    );
  };

  const BottomNav = () => (
    <div className="fixed bottom-0 left-0 right-0 bg-gray-900 border-t border-gray-800 px-4 py-2">
      <div className="grid grid-cols-4 gap-2 max-w-3xl mx-auto">
        <button onClick={() => setView(View.DASHBOARD)} className={`flex flex-col items-center gap-1 py-2 rounded-lg ${view === View.DASHBOARD ? "bg-gray-800 text-white" : "text-gray-400"}`}>
          <Home className="w-5 h-5" />
          <span className="text-xs">{t.dashboard}</span>
        </button>
        <button onClick={() => setView(View.PORTFOLIO)} className={`flex flex-col items-center gap-1 py-2 rounded-lg ${view === View.PORTFOLIO ? "bg-gray-800 text-white" : "text-gray-400"}`}>
          <PieChart className="w-5 h-5" />
          <span className="text-xs">{t.portfolio}</span>
        </button>
        <button onClick={() => setView(View.BUDGET)} className={`flex flex-col items-center gap-1 py-2 rounded-lg ${view === View.BUDGET ? "bg-gray-800 text-white" : "text-gray-400"}`}>
          <Wallet className="w-5 h-5" />
          <span className="text-xs">{t.budget}</span>
        </button>
        <button onClick={() => setView(View.SHARED)} className={`flex flex-col items-center gap-1 py-2 rounded-lg ${view === View.SHARED ? "bg-gray-800 text-white" : "text-gray-400"}`}>
          <Users className="w-5 h-5" />
          <span className="text-xs">{t.sharedFinances}</span>
        </button>
      </div>
    </div>
  );

  // Loading
  if (state.loading) {
    return (
      <div className="min-h-screen bg-gray-900 text-gray-100 flex items-center justify-center">
        {t.loading}
      </div>
    );
  }

  // Main render
  return (
    <div className="min-h-screen bg-gray-900 text-gray-100">
      <Header />
      {(() => {
        switch (view) {
          case View.DASHBOARD:
            return <Dashboard />;
          case View.PORTFOLIO:
            return <Portfolio />;
          case View.BUDGET:
            return <Budget />;
          case View.SHARED:
            return <Shared />;
          default:
            return <Dashboard />;
        }
      })()}
      <BottomNav />
    </div>
  );
}


