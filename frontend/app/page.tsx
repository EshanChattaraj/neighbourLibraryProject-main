"use client";

import Link from 'next/link';
import { useEffect, useMemo, useState } from 'react';
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from 'recharts';

const API_BASE = 'http://localhost:8000';
const DEMO_PAGE_SIZE = 50;

const emptyBookForm = {
  id: null as number | null,
  title: '',
  isbn: '',
  published_year: '',
  authors: '',
  categories: '',
  is_available: true,
};

const emptyMemberForm = {
  id: null as number | null,
  full_name: '',
  email: '',
  phone: '',
};

export default function HomePage() {
  const [status, setStatus] = useState('Loading...');
  const [dashboard, setDashboard] = useState<any>(null);
  const [message, setMessage] = useState('');
  const [demoStatus, setDemoStatus] = useState('No demo data loaded yet.');

  const [loginUsername, setLoginUsername] = useState('EshanChattaraj');
  const [loginPassword, setLoginPassword] = useState('DemoPass123!');
  const [authToken, setAuthToken] = useState<string | null>(null);
  const [currentUser, setCurrentUser] = useState<string | null>(null);
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  const [activeTab, setActiveTab] = useState<'books' | 'members' | 'borrowed' | 'overdue'>('books');
  const [members, setMembers] = useState<any[]>([]);
  const [books, setBooks] = useState<any[]>([]);
  const [borrowedList, setBorrowedList] = useState<any[]>([]);
  const [overdueList, setOverdueList] = useState<any[]>([]);

  const [selectedMemberId, setSelectedMemberId] = useState('');
  const [selectedBookId, setSelectedBookId] = useState('');
  const [selectedBorrowingId, setSelectedBorrowingId] = useState('');

  const [searchQuery, setSearchQuery] = useState('');
  const [searchPage, setSearchPage] = useState(1);
  const [searchPageSize, setSearchPageSize] = useState(10);
  const [searchSortBy, setSearchSortBy] = useState('created_at');
  const [searchSortOrder, setSearchSortOrder] = useState('desc');
  const [searchAvailable, setSearchAvailable] = useState('all');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [searchTotal, setSearchTotal] = useState(0);

  const [bookForm, setBookForm] = useState(emptyBookForm);
  const [memberForm, setMemberForm] = useState(emptyMemberForm);

  const totalBooks = dashboard?.statistics?.total_books ?? 0;
  const borrowedBooks = dashboard?.statistics?.borrowed_books ?? 0;
  const availableBooks = Math.max(totalBooks - borrowedBooks, 0);
  const overdueBooks = dashboard?.statistics?.overdue_books ?? 0;

  const inventoryData = [
    { name: 'Available', value: availableBooks },
    { name: 'Borrowed', value: borrowedBooks },
    { name: 'Overdue', value: overdueBooks },
  ];

  const topBorrowersChart = dashboard?.top_borrowers?.map((borrower: any) => ({
    name: borrower.member,
    value: borrower.borrowed_count,
  })) ?? [];

  const memberMap = useMemo(() => new Map(members.map((member) => [member.id, member])), [members]);
  const bookMap = useMemo(() => new Map(books.map((book) => [book.id, book])), [books]);

  useEffect(() => {
    refreshStatus();
  }, []);

  useEffect(() => {
    if (isLoggedIn) {
      loadDashboard();
      loadTabData(activeTab);
    }
  }, [isLoggedIn, activeTab]);

  async function refreshStatus() {
    try {
      const res = await fetch(`${API_BASE}/health`);
      const data = await res.json();
      setStatus(data.status);
    } catch {
      setStatus('Offline');
    }
  }

  async function registerDemoUser() {
    try {
      await fetch(`${API_BASE}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: loginUsername,
          email: 'eshan@example.com',
          password: loginPassword,
          role: 'librarian',
        }),
      });
    } catch {
      // ignore duplicate account errors
    }
  }

  async function loginUser() {
    setMessage('Logging in...');

    const payload = { username: loginUsername, password: loginPassword };
    let response = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    if (response.status === 401) {
      await registerDemoUser();
      response = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
    }

    if (!response.ok) {
      const errorText = await response.text();
      setMessage(`Login failed: ${errorText || response.status}`);
      return;
    }

    const data = await response.json();
    setAuthToken(data.access_token);
    setCurrentUser(loginUsername);
    setIsLoggedIn(true);
    setMessage(`Logged in as ${loginUsername}`);
  }

  function logoutUser() {
    setIsLoggedIn(false);
    setAuthToken(null);
    setCurrentUser(null);
    setMessage('Logged out.');
    setDashboard(null);
    setMembers([]);
    setBooks([]);
    setBorrowedList([]);
    setOverdueList([]);
  }

  async function authorizedFetch(url: string, options: RequestInit = {}) {
    if (!authToken) {
      throw new Error('Please log in to perform this action.');
    }
    const headers = { ...(options.headers || {}), Authorization: `Bearer ${authToken}` };
    return fetch(url, { ...options, headers });
  }

  async function loadDashboard() {
    try {
      const res = await fetch(`${API_BASE}/api/v1/dashboard/summary`);
      const data = await res.json();
      setDashboard(data);
    } catch (error) {
      console.error('Dashboard load failed', error);
      setDashboard(null);
    }
  }

  async function loadBooks() {
    try {
      const res = await fetch(`${API_BASE}/api/v1/books?page=1&page_size=${DEMO_PAGE_SIZE}`);
      const data = await res.json();
      if (res.ok) {
        setBooks(data.books ?? data);
      }
    } catch (error) {
      console.error('Load books failed', error);
      setBooks([]);
    }
  }

  async function loadMembers() {
    if (!isLoggedIn) return;
    try {
      const res = await authorizedFetch(`${API_BASE}/api/v1/members?page=1&page_size=${DEMO_PAGE_SIZE}`);
      const data = await res.json();
      if (res.ok) {
        setMembers(data.members ?? data);
      }
    } catch (error) {
      console.error('Load members failed', error);
      setMembers([]);
    }
  }

  async function loadBorrowed() {
    try {
      const res = await fetch(`${API_BASE}/api/v1/borrowings`);
      const data = await res.json();
      if (res.ok) {
        setBorrowedList(Array.isArray(data) ? data : data.borrowings ?? []);
      } else {
        console.error('Load borrowed failed', data);
        setBorrowedList([]);
      }
    } catch (error) {
      console.error('Load borrowed failed', error);
      setBorrowedList([]);
    }
  }

  async function loadOverdue() {
    try {
      const res = await fetch(`${API_BASE}/api/v1/borrowings/overdue`);
      const data = await res.json();
      if (res.ok) {
        setOverdueList(Array.isArray(data) ? data : data.borrowings ?? []);
      } else {
        console.error('Load overdue failed', data);
        setOverdueList([]);
      }
    } catch (error) {
      console.error('Load overdue failed', error);
      setOverdueList([]);
    }
  }

  async function loadTabData(tab: 'books' | 'members' | 'borrowed' | 'overdue') {
    if (tab === 'books') {
      await loadBooks();
    } else if (tab === 'members') {
      await loadMembers();
    } else if (tab === 'borrowed') {
      await Promise.all([loadBorrowed(), loadMembers(), loadBooks()]);
    } else {
      await Promise.all([loadOverdue(), loadMembers(), loadBooks()]);
    }
  }

  function parseList(value: string) {
    return value
      .split(',')
      .map((item) => item.trim())
      .filter(Boolean);
  }

  async function handleBorrow() {
    if (!selectedMemberId || !selectedBookId) {
      setMessage('Select a member and a book first.');
      return;
    }
    setMessage('Borrowing book...');
    const response = await authorizedFetch(`${API_BASE}/api/v1/borrowings`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ member_id: Number(selectedMemberId), book_id: Number(selectedBookId) }),
    });
    const data = await response.json();
    if (!response.ok) {
      setMessage(`Borrow failed: ${data.detail ?? response.status}`);
      return;
    }
    setMessage('Book borrowed successfully.');
    loadTabData(activeTab);
    loadDashboard();
  }

  async function handleReturn(borrowingId?: number) {
    const id = borrowingId ?? Number(selectedBorrowingId);
    if (!id) {
      setMessage('Select a borrowing record to return.');
      return;
    }
    setMessage('Returning book...');
    const response = await authorizedFetch(`${API_BASE}/api/v1/borrowings/${id}/return`, {
      method: 'POST',
    });
    const data = await response.json();
    if (!response.ok) {
      setMessage(`Return failed: ${data.detail ?? response.status}`);
      return;
    }
    setMessage('Book returned successfully.');
    loadTabData(activeTab);
    loadDashboard();
  }

  async function handleReserve(bookIdParam?: number) {
    if (!selectedMemberId || !(bookIdParam ?? selectedBookId)) {
      setMessage('Select a member and a book first.');
      return;
    }
    const bookId = bookIdParam ?? Number(selectedBookId);
    setMessage('Creating reservation...');
    const response = await authorizedFetch(`${API_BASE}/api/v1/borrowings/reserve`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ member_id: Number(selectedMemberId), book_id: bookId }),
    });
    const data = await response.json();
    if (!response.ok) {
      setMessage(`Reserve failed: ${data.detail ?? response.status}`);
      return;
    }
    setMessage('Reservation created successfully.');
    loadTabData(activeTab);
    loadDashboard();
  }

  async function runSearch() {
    setMessage('Searching books...');
    const params = new URLSearchParams();
    if (searchQuery) params.set('query', searchQuery);
    params.set('page', String(searchPage));
    params.set('page_size', String(searchPageSize));
    params.set('sort_by', searchSortBy);
    params.set('sort_order', searchSortOrder);
    if (searchAvailable !== 'all') params.set('available', String(searchAvailable === 'true'));

    const response = await fetch(`${API_BASE}/api/v1/books?${params.toString()}`);
    const data = await response.json();
    if (!response.ok) {
      setMessage(`Search failed: ${data.detail ?? response.status}`);
      setSearchResults([]);
      setSearchTotal(0);
      return;
    }
    setSearchResults(data.books ?? data);
    setSearchTotal(data.total ?? data.books?.length ?? 0);
    setMessage(`Found ${data.total ?? data.books?.length ?? 0} books.`);
  }

  function formatDate(value: string | null) {
    return value ? new Date(value).toLocaleDateString() : '-';
  }

  async function saveBook() {
    if (!isLoggedIn) {
      setMessage('Please log in before saving books.');
      return;
    }

    if (!bookForm.title || !bookForm.isbn) {
      setMessage('Book title and ISBN are required.');
      return;
    }

    const payload = {
      title: bookForm.title,
      isbn: bookForm.isbn,
      published_year: Number(bookForm.published_year) || null,
      authors: parseList(bookForm.authors),
      categories: parseList(bookForm.categories),
      is_available: bookForm.is_available,
    };

    try {
      const url = bookForm.id ? `${API_BASE}/api/v1/books/${bookForm.id}` : `${API_BASE}/api/v1/books`;
      const method = bookForm.id ? 'PUT' : 'POST';
      const res = await authorizedFetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) {
        setMessage(`Book save failed: ${data.detail ?? res.status}`);
        return;
      }
      setMessage(bookForm.id ? 'Book updated successfully.' : 'Book added successfully.');
      setBookForm(emptyBookForm);
      loadBooks();
      loadDashboard();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Book save failed.');
    }
  }

  async function deleteBook(bookId: number) {
    if (!isLoggedIn) {
      setMessage('Please log in before deleting books.');
      return;
    }
    if (!confirm('Delete this book?')) return;

    try {
      const res = await authorizedFetch(`${API_BASE}/api/v1/books/${bookId}`, { method: 'DELETE' });
      const data = await res.json();
      if (!res.ok) {
        setMessage(`Delete failed: ${data.detail ?? res.status}`);
        return;
      }
      setMessage('Book deleted.');
      if (bookForm.id === bookId) setBookForm(emptyBookForm);
      loadBooks();
      loadDashboard();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Book delete failed.');
    }
  }

  function editBook(book: any) {
    setBookForm({
      id: book.id,
      title: book.title ?? '',
      isbn: book.isbn ?? '',
      published_year: String(book.published_year ?? ''),
      authors: (book.authors ?? []).join(', '),
      categories: (book.categories ?? []).join(', '),
      is_available: book.is_available ?? true,
    });
  }

  function clearBookForm() {
    setBookForm(emptyBookForm);
  }

  async function saveMember() {
    if (!isLoggedIn) {
      setMessage('Please log in before saving members.');
      return;
    }

    if (!memberForm.full_name || !memberForm.email) {
      setMessage('Member name and email are required.');
      return;
    }

    const payload = {
      full_name: memberForm.full_name,
      email: memberForm.email,
      phone: memberForm.phone,
    };

    try {
      const url = memberForm.id ? `${API_BASE}/api/v1/members/${memberForm.id}` : `${API_BASE}/api/v1/members`;
      const method = memberForm.id ? 'PUT' : 'POST';
      const res = await authorizedFetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (!res.ok) {
        setMessage(`Member save failed: ${data.detail ?? res.status}`);
        return;
      }
      setMessage(memberForm.id ? 'Member updated successfully.' : 'Member added successfully.');
      setMemberForm(emptyMemberForm);
      loadMembers();
      loadDashboard();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Member save failed.');
    }
  }

  async function deleteMember(memberId: number) {
    if (!isLoggedIn) {
      setMessage('Please log in before deleting members.');
      return;
    }
    if (!confirm('Deactivate this member?')) return;

    try {
      const res = await authorizedFetch(`${API_BASE}/api/v1/members/${memberId}`, { method: 'DELETE' });
      const data = await res.json();
      if (!res.ok) {
        setMessage(`Delete failed: ${data.detail ?? res.status}`);
        return;
      }
      setMessage('Member deactivated.');
      if (memberForm.id === memberId) setMemberForm(emptyMemberForm);
      loadMembers();
      loadDashboard();
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Member delete failed.');
    }
  }

  function editMember(member: any) {
    setMemberForm({
      id: member.id,
      full_name: member.full_name ?? '',
      email: member.email ?? '',
      phone: member.phone ?? '',
    });
  }

  function clearMemberForm() {
    setMemberForm(emptyMemberForm);
  }

  function renderTabButtons() {
    const tabs = [
      { key: 'books', label: 'Books' },
      { key: 'members', label: 'Members' },
      { key: 'borrowed', label: 'Borrowed' },
      { key: 'overdue', label: 'Overdue' },
    ] as const;

    return (
      <div className="tab-nav">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            className={`button tertiary ${activeTab === tab.key ? 'active-tab' : ''}`}
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </div>
    );
  }

  function renderActiveTab() {
    if (activeTab === 'books') {
      return (
        <div>
          <div className="panel-heading section-heading">
            <div>
              <h2>Books</h2>
              <span>Inventory, edits, and book management.</span>
            </div>
            <button className="button secondary" onClick={loadBooks}>
              Refresh books
            </button>
          </div>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Title</th>
                  <th>ISBN</th>
                  <th>Year</th>
                  <th>Available</th>
                  <th>Authors</th>
                  <th>Categories</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {books.length ? (
                  books.map((book) => (
                    <tr key={book.id}>
                      <td>{book.id}</td>
                      <td>{book.title}</td>
                      <td>{book.isbn}</td>
                      <td>{book.published_year ?? '-'}</td>
                      <td>{book.is_available ? 'Yes' : 'No'}</td>
                      <td>{book.authors?.join(', ') ?? '-'}</td>
                      <td>{book.categories?.join(', ') ?? '-'}</td>
                      <td className="table-row-action">
                        <button className="button tertiary" onClick={() => editBook(book)}>
                          Edit
                        </button>
                        <button className="button secondary" onClick={() => deleteBook(book.id)}>
                          Delete
                        </button>
                        <button className="button primary" onClick={() => { setSelectedBookId(String(book.id)); handleBorrow(); }}>
                          Borrow
                        </button>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={8} className="muted-row">
                      No books available yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
          <div className="panel section-panel">
            <div className="panel-heading section-heading">
              <div>
                <h3>{bookForm.id ? 'Edit book' : 'Add book'}</h3>
                <span>Use the form to add or update a book.</span>
              </div>
            </div>
            <div className="form-grid">
              <label>
                Title
                <input value={bookForm.title} onChange={(e) => setBookForm({ ...bookForm, title: e.target.value })} />
              </label>
              <label>
                ISBN
                <input value={bookForm.isbn} onChange={(e) => setBookForm({ ...bookForm, isbn: e.target.value })} />
              </label>
              <label>
                Year
                <input type="number" value={bookForm.published_year} onChange={(e) => setBookForm({ ...bookForm, published_year: e.target.value })} />
              </label>
              <label>
                Authors
                <input value={bookForm.authors} onChange={(e) => setBookForm({ ...bookForm, authors: e.target.value })} placeholder="Comma-separated" />
              </label>
              <label>
                Categories
                <input value={bookForm.categories} onChange={(e) => setBookForm({ ...bookForm, categories: e.target.value })} placeholder="Comma-separated" />
              </label>
              <label>
                Available
                <select value={String(bookForm.is_available)} onChange={(e) => setBookForm({ ...bookForm, is_available: e.target.value === 'true' })}>
                  <option value="true">Yes</option>
                  <option value="false">No</option>
                </select>
              </label>
            </div>
            <div className="button-group">
              <button className="button primary" onClick={saveBook}>{bookForm.id ? 'Save changes' : 'Add book'}</button>
              <button className="button secondary" onClick={clearBookForm}>Clear</button>
            </div>
          </div>
        </div>
      );
    }

    if (activeTab === 'members') {
      return (
        <div>
          <div className="panel-heading section-heading">
            <div>
              <h2>Members</h2>
              <span>Member list, registration, and updates.</span>
            </div>
            <button className="button secondary" onClick={loadMembers}>
              Refresh members
            </button>
          </div>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Phone</th>
                  <th>Active</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {members.length ? (
                  members.map((member) => (
                    <tr key={member.id}>
                      <td>{member.id}</td>
                      <td>{member.full_name}</td>
                      <td>{member.email}</td>
                      <td>{member.phone ?? '-'}</td>
                      <td>{member.is_active ? 'Yes' : 'No'}</td>
                      <td className="table-row-action">
                        <button className="button tertiary" onClick={() => editMember(member)}>
                          Edit
                        </button>
                        <button className="button secondary" onClick={() => deleteMember(member.id)}>
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={6} className="muted-row">
                      No members found yet.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
          <div className="panel section-panel">
            <div className="panel-heading section-heading">
              <div>
                <h3>{memberForm.id ? 'Edit member' : 'Add member'}</h3>
                <span>Use the form to add or update a member.</span>
              </div>
            </div>
            <div className="form-grid">
              <label>
                Name
                <input value={memberForm.full_name} onChange={(e) => setMemberForm({ ...memberForm, full_name: e.target.value })} />
              </label>
              <label>
                Email
                <input value={memberForm.email} onChange={(e) => setMemberForm({ ...memberForm, email: e.target.value })} />
              </label>
              <label>
                Phone
                <input value={memberForm.phone} onChange={(e) => setMemberForm({ ...memberForm, phone: e.target.value })} />
              </label>
            </div>
            <div className="button-group">
              <button className="button primary" onClick={saveMember}>{memberForm.id ? 'Save changes' : 'Add member'}</button>
              <button className="button secondary" onClick={clearMemberForm}>Clear</button>
            </div>
          </div>
        </div>
      );
    }

    if (activeTab === 'borrowed') {
      return (
        <div>
          <div className="panel-heading section-heading">
            <div>
              <h2>Borrowed</h2>
              <span>Current active loans and book borrowers.</span>
            </div>
            <button className="button secondary" onClick={loadBorrowed}>
              Refresh borrowed
            </button>
          </div>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Member</th>
                  <th>Book</th>
                  <th>Borrowed</th>
                  <th>Due</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {borrowedList.length ? (
                  borrowedList.map((borrow) => {
                    const member = memberMap.get(borrow.member_id);
                    const book = bookMap.get(borrow.book_id);
                    return (
                      <tr key={borrow.id}>
                        <td>{borrow.id}</td>
                        <td>{member?.full_name ?? `Member ${borrow.member_id}`}</td>
                        <td>{book?.title ?? `Book ${borrow.book_id}`}</td>
                        <td>{formatDate(borrow.borrowed_at)}</td>
                        <td>{formatDate(borrow.due_date)}</td>
                        <td>{borrow.is_returned ? 'Returned' : 'Active'}</td>
                        <td>
                          {!borrow.is_returned ? (
                            <button className="button tertiary" onClick={() => handleReturn(borrow.id)}>
                              Return
                            </button>
                          ) : (
                            <span className="muted">Done</span>
                          )}
                        </td>
                      </tr>
                    );
                  })
                ) : (
                  <tr>
                    <td colSpan={7} className="muted-row">
                      No borrowed records found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      );
    }

    if (activeTab === 'overdue') {
      return (
        <div>
          <div className="panel-heading section-heading">
            <div>
              <h2>Overdue</h2>
              <span>Outstanding loans past due date.</span>
            </div>
            <button className="button secondary" onClick={loadOverdue}>
              Refresh overdue
            </button>
          </div>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Member</th>
                  <th>Book</th>
                  <th>Borrowed</th>
                  <th>Due</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {overdueList.length ? (
                  overdueList.map((borrow) => {
                    const member = memberMap.get(borrow.member_id);
                    const book = bookMap.get(borrow.book_id);
                    return (
                      <tr key={borrow.id}>
                        <td>{borrow.id}</td>
                        <td>{member?.full_name ?? `Member ${borrow.member_id}`}</td>
                        <td>{book?.title ?? `Book ${borrow.book_id}`}</td>
                        <td>{formatDate(borrow.borrowed_at)}</td>
                        <td>{formatDate(borrow.due_date)}</td>
                        <td>
                          <button className="button tertiary" onClick={() => handleReturn(borrow.id)}>
                            Return
                          </button>
                        </td>
                      </tr>
                    );
                  })
                ) : (
                  <tr>
                    <td colSpan={6} className="muted-row">
                      No overdue items at the moment.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      );
    }

    return null;
  }

  async function setupDemoData() {
    if (!isLoggedIn) {
      await loginUser();
      if (!isLoggedIn) return;
    }
    setMessage('Loading demo data...');
    setDemoStatus('Loading demo data...');

    try {
      await registerDemoUser();

      const booksToCreate = [
        { title: 'The Neighborhood Library', isbn: '9781234567897', published_year: 2023, authors: ['Eshan Chattaraj'], categories: ['Community', 'Management'] },
        { title: 'Modern Lending Systems', isbn: '9789876543210', published_year: 2024, authors: ['Jane Library'], categories: ['Technology', 'Library'] },
        { title: 'Neighborhood Reading Habits', isbn: '9781112223334', published_year: 2022, authors: ['Amira Santos'], categories: ['Lifestyle', 'Education'] },
      ];

      const memberProfiles = [
        { full_name: 'Eshan Chattaraj', email: 'eshan.member@example.com', phone: '0011' },
        { full_name: 'Mia Rivera', email: 'mia.rivera@example.com', phone: '0022' },
        { full_name: 'Noah Patel', email: 'noah.patel@example.com', phone: '0033' },
        { full_name: 'Sophia Chen', email: 'sophia.chen@example.com', phone: '0044' },
      ];

      const createdBooks: any[] = [];
      for (const book of booksToCreate) {
        const response = await authorizedFetch(`${API_BASE}/api/v1/books`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(book),
        });
        if (response.ok) {
          createdBooks.push(await response.json());
        }
      }

      const createdMembers: any[] = [];
      for (const profile of memberProfiles) {
        const response = await authorizedFetch(`${API_BASE}/api/v1/members`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(profile),
        });
        if (response.ok) {
          createdMembers.push(await response.json());
        }
      }

      if (createdBooks.length >= 1 && createdMembers.length >= 1) {
        await authorizedFetch(`${API_BASE}/api/v1/borrowings`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ member_id: createdMembers[0].id, book_id: createdBooks[0].id }),
        });
      }

      await loadDashboard();
      await loadTabData(activeTab);
      setDemoStatus('Demo data loaded. Use the tables below to review sample records.');
      setMessage('Demo records created successfully.');
    } catch (error) {
      console.error(error);
      setMessage(error instanceof Error ? error.message : 'Failed to load demo records.');
      setDemoStatus('Demo load failed.');
    }
  }

  const hasAuth = isLoggedIn && authToken;

  function renderNavigation() {
    return (
      <div className="top-toolbar">
        <a className="nav-button" href="http://localhost:8000/docs" target="_blank" rel="noreferrer">
          Swagger
        </a>
        <a className="nav-button" href="http://localhost:8000" target="_blank" rel="noreferrer">
          Backend
        </a>
        {/* <Link className="nav-button" href="/grpc-info">
          gRPC Info
        </Link>
        <Link className="nav-button" href="/grpc-info">
          gRPC
        </Link>
        <Link className="nav-button" href="/manage">
          Manage
        </Link> */}
      </div>
    );
  }

  function renderLogin() {
    return (
      <section className="panel login-card">
        <div className="panel-heading section-heading">
          <div>
            <h2>Librarian login</h2>
            <span>Use the demo credentials to open the dashboard.</span>
          </div>
        </div>
        <div className="login-grid">
          <label>
            Username
            <input value={loginUsername} onChange={(e) => setLoginUsername(e.target.value)} />
          </label>
          <label>
            Password
            <input type="password" value={loginPassword} onChange={(e) => setLoginPassword(e.target.value)} />
          </label>
        </div>
        <div className="button-group">
          <button className="button primary" onClick={loginUser}>
            Login as Librarian
          </button>
          <button className="button secondary" onClick={setupDemoData}>
            Login + Load Demo Data
          </button>
        </div>
        <div className="feedback-message">{message}</div>
      </section>
    );
  }

  function renderDashboard() {
    return (
      <>
        <header className="page-header">
          <div>
            <p className="eyebrow">Neighborhood Library</p>
            <h1>Library Operations Dashboard</h1>
            <p className="hero-text">
              Manage books, members, lending, and overdue activity from a clean, responsive interface.
            </p>
          </div>
          <div className="header-actions">
            <button className="button primary" onClick={setupDemoData}>
              Load Demo Data
            </button>
            <button className="button secondary" onClick={() => { loadDashboard(); loadTabData(activeTab); }}>
              Refresh All
            </button>
            <button className="button tertiary" onClick={logoutUser}>
              Logout
            </button>
          </div>
        </header>

        <section className="status-bar">
          <div>
            Backend: <strong>{status}</strong>
          </div>
          <div>{demoStatus}</div>
          <div>
            User: <strong>{currentUser}</strong>
          </div>
        </section>

        <section className="cards-grid">
          <article className="kpi-card">
            <span>Books</span>
            <strong>{dashboard?.statistics?.total_books ?? '-'}</strong>
          </article>
          <article className="kpi-card">
            <span>Members</span>
            <strong>{dashboard?.statistics?.total_members ?? '-'}</strong>
          </article>
          <article className="kpi-card">
            <span>Borrowed</span>
            <strong>{dashboard?.statistics?.borrowed_books ?? '-'}</strong>
          </article>
          <article className="kpi-card">
            <span>Overdue</span>
            <strong>{dashboard?.statistics?.overdue_books ?? '-'}</strong>
          </article>
        </section>

        <section className="dashboard-grid">
          <article className="panel">
            <div className="panel-heading">
              <h2>Book Inventory</h2>
              <span>Total stock distribution</span>
            </div>
            <div className="chart-wrap">
              <ResponsiveContainer width="100%" height={260}>
                <BarChart data={inventoryData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis dataKey="name" tickLine={false} axisLine={false} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Legend verticalAlign="top" height={24} />
                  <Bar dataKey="value" fill="#4338ca" radius={[10, 10, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </article>

          <article className="panel">
            <div className="panel-heading">
              <h2>Borrowing Mix</h2>
              <span>Active vs available books</span>
            </div>
            <div className="chart-wrap secondary">
              <ResponsiveContainer width="100%" height={260}>
                <PieChart>
                  <Pie data={inventoryData} dataKey="value" nameKey="name" innerRadius={60} outerRadius={90} paddingAngle={4}>
                    <Cell fill="#4338ca" />
                    <Cell fill="#c7d2fe" />
                    <Cell fill="#f97316" />
                  </Pie>
                  <Tooltip formatter={(value: any) => [String(value ?? 0), 'books']} />
                  <Legend verticalAlign="bottom" height={36} />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </article>

          <article className="panel small-panel">
            <div className="panel-heading">
              <h2>Top borrowers</h2>
            </div>
            <div className="chart-wrap secondary">
              <ResponsiveContainer width="100%" height={220}>
                <BarChart data={topBorrowersChart} layout="vertical" margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                  <XAxis type="number" hide />
                  <YAxis dataKey="name" type="category" width={120} tickLine={false} axisLine={false} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#4338ca" radius={[10, 10, 10, 10]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </article>

          <article className="panel small-panel">
            <div className="panel-heading">
              <h2>KPIs</h2>
            </div>
            <ul className="kpi-list">
              <li>
                <span>Active reservations</span>
                <strong>{dashboard?.statistics?.active_reservations ?? '-'}</strong>
              </li>
              <li>
                <span>Recent borrowers</span>
                <strong>{dashboard?.top_borrowers?.length ?? '-'}</strong>
              </li>
              <li>
                <span>Search results</span>
                <strong>{searchTotal}</strong>
              </li>
            </ul>
          </article>

          <article className="panel wide-panel">
            <div className="panel-heading">
              <h2>Recent Activity</h2>
            </div>
            <div className="activity-list">
              {dashboard?.recent_activity?.length ? (
                dashboard.recent_activity.map((item: any, index: number) => (
                  <div key={index} className="activity-item">
                    <div className="activity-title">{item.member}</div>
                    <div className="activity-detail">
                      {item.type} <strong>{item.book}</strong>
                    </div>
                    <div className="activity-meta">{new Date(item.timestamp).toLocaleString()}</div>
                  </div>
                ))
              ) : (
                <p className="muted">No recent activity yet.</p>
              )}
            </div>
          </article>
        </section>

        <section className="split-grid">
          <article className="panel wide-panel">
            <div className="panel-heading section-heading">
              <div>
                <h2>Library navigation</h2>
                <span>Choose a section to inspect books, members, borrowed or overdue items.</span>
              </div>
            </div>
            {renderTabButtons()}
            <div className="panel-inner">{renderActiveTab()}</div>
          </article>
        </section>

        <section className="split-grid">
          <article className="panel">
            <div className="panel-heading">
              <h2>Borrow / Reserve / Return</h2>
              <span>Use selected record IDs from the tables above.</span>
            </div>
            <div className="form-grid">
              <label>
                Selected member ID
                <input value={selectedMemberId} onChange={(e) => setSelectedMemberId(e.target.value)} type="number" placeholder="Member ID" />
              </label>
              <label>
                Selected book ID
                <input value={selectedBookId} onChange={(e) => setSelectedBookId(e.target.value)} type="number" placeholder="Book ID" />
              </label>
              <label>
                Selected borrowing ID
                <input value={selectedBorrowingId} onChange={(e) => setSelectedBorrowingId(e.target.value)} type="number" placeholder="Borrowing ID" />
              </label>
            </div>
            <div className="button-group">
              <button className="button primary" onClick={handleBorrow}>Borrow</button>
              <button className="button secondary" onClick={() => handleReserve()}>Reserve</button>
              <button className="button tertiary" onClick={() => handleReturn()}>
                Return
              </button>
            </div>
            <div className="feedback-message">{message}</div>
          </article>

          <article className="panel">
            <div className="panel-heading">
              <h2>Book Search</h2>
              <span>Find books by title, author, ISBN, and availability.</span>
            </div>
            <div className="form-grid">
              <label>
                Search query
                <input value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} placeholder="Search title, author, ISBN" />
              </label>
              <label>
                Availability
                <select value={searchAvailable} onChange={(e) => setSearchAvailable(e.target.value)}>
                  <option value="all">All</option>
                  <option value="true">Available</option>
                  <option value="false">Unavailable</option>
                </select>
              </label>
              <label>
                Sort by
                <select value={searchSortBy} onChange={(e) => setSearchSortBy(e.target.value)}>
                  <option value="created_at">Created</option>
                  <option value="title">Title</option>
                  <option value="published_year">Year</option>
                </select>
              </label>
              <label>
                Order
                <select value={searchSortOrder} onChange={(e) => setSearchSortOrder(e.target.value)}>
                  <option value="desc">Desc</option>
                  <option value="asc">Asc</option>
                </select>
              </label>
              <label>
                Page size
                <input type="number" min={1} max={50} value={searchPageSize} onChange={(e) => setSearchPageSize(Number(e.target.value))} />
              </label>
              <label>
                Page
                <input type="number" min={1} value={searchPage} onChange={(e) => setSearchPage(Number(e.target.value))} />
              </label>
            </div>
            <button className="button primary full-width" onClick={runSearch}>Search books</button>
            <div className="table-scroll">
              <table className="data-table">
                <thead>
                  <tr>
                    <th>Title</th>
                    <th>ISBN</th>
                    <th>Available</th>
                    <th>Authors</th>
                  </tr>
                </thead>
                <tbody>
                  {searchResults.length ? (
                    searchResults.map((book) => (
                      <tr key={book.id}>
                        <td>{book.title}</td>
                        <td>{book.isbn}</td>
                        <td>{book.is_available ? 'Yes' : 'No'}</td>
                        <td>{book.authors?.join(', ') ?? '-'}</td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={4} className="muted-row">
                        Search for books to see results.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </article>
        </section>
      </>
    );
  }

  return (
    <main className="page-shell">
      {renderNavigation()}
      {hasAuth ? renderDashboard() : renderLogin()}
    </main>
  );
}
