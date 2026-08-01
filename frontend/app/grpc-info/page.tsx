import Link from 'next/link';

export default function GrpcInfoPage() {
  return (
    <main style={{ padding: '2rem', fontFamily: 'Inter, system-ui, sans-serif', color: '#1f2937' }}>
      <h1>gRPC / Protobuf Status</h1>
      <p>This project currently does not include gRPC services or Protobuf schema files.</p>
      <p>
        The backend is implemented as a REST API only, with endpoints under <code>/api/v1</code> and authentication under <code>/auth</code>.
      </p>
      <section style={{ marginTop: '1.5rem' }}>
        <h2>What was checked</h2>
        <ul>
          <li>No <code>.proto</code> files were found in the repository.</li>
          <li>No gRPC service definitions, generated gRPC server stubs, or gRPC client files were found.</li>
          <li>The frontend and backend currently rely on REST endpoints only.</li>
        </ul>
      </section>
      <section style={{ marginTop: '1.5rem' }}>
        <h2>Next steps</h2>
        <p>If you want to add gRPC support, create Protobuf definitions and a gRPC server implementation alongside the existing REST API.</p>
      </section>
      <p style={{ marginTop: '2rem' }}>
        <Link href="/">← Back to dashboard</Link>
      </p>
    </main>
  );
}
