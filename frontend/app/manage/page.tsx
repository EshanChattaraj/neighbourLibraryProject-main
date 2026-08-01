import Link from 'next/link';

export default function ManagePage() {
  return (
    <main style={{ padding: '2rem', fontFamily: 'Inter, system-ui, sans-serif', color: '#1f2937' }}>
      <h1>Manage</h1>
      <p>This page is a placeholder for management actions.</p>
      <p>The current frontend focuses on dashboard, books, members, borrowing, reservation, and return workflows.</p>
      <p>If you want, this page can be expanded into an admin panel for roles, permissions, or advanced settings.</p>
      <p style={{ marginTop: '2rem' }}>
        <Link href="/">← Back to dashboard</Link>
      </p>
    </main>
  );
}
