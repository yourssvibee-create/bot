export default function HomePage() {
  const services = [
    { name: "Cold Email", desc: "Converting outbound drafted overnight." },
    { name: "Newsletter Draft", desc: "Ready-to-send issue in 24 hours." },
    { name: "Product Descriptions", desc: "Listing copy that moves units." },
    { name: "Resume Rewrites", desc: "ATS-ready, hiring-manager-ready." },
    { name: "Social Post Packs", desc: "7 days of on-brand content." },
  ];
  return (
    <main style={{ maxWidth: 880, margin: "0 auto", padding: "64px 24px" }}>
      <header>
        <p style={{ opacity: 0.6, fontSize: 14, margin: 0 }}>Bot 14</p>
        <h1 style={{ fontSize: 48, margin: "8px 0 16px", lineHeight: 1.1 }}>
          Services, delivered.
        </h1>
        <p style={{ opacity: 0.8, fontSize: 18, maxWidth: 560 }}>
          Done-for-you deliverables, drafted overnight, reviewed before send.
          Powered by the Ominvo bot network.
        </p>
      </header>
      <section style={{ marginTop: 56 }}>
        <h2 style={{ fontSize: 22, opacity: 0.8, margin: "0 0 16px" }}>
          What we do
        </h2>
        <ul style={{ listStyle: "none", padding: 0, margin: 0 }}>
          {services.map((s) => (
            <li
              key={s.name}
              style={{
                padding: "16px 20px",
                borderBottom: "1px solid rgba(255,255,255,0.08)",
                display: "flex",
                justifyContent: "space-between",
                gap: 16,
              }}
            >
              <span style={{ fontWeight: 600 }}>{s.name}</span>
              <span style={{ opacity: 0.6, textAlign: "right" }}>{s.desc}</span>
            </li>
          ))}
        </ul>
      </section>
      <footer style={{ marginTop: 80, opacity: 0.4, fontSize: 12 }}>
        Bot 14 · Ominvo
      </footer>
    </main>
  );
}
