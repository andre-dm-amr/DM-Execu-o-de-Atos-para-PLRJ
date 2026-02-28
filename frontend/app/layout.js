export default function RootLayout({ children }) {
  return (
    <html lang="pt-br">
      <body style={{ fontFamily: 'Arial', margin: 20 }}>
        <h1>dm-plrj-ops</h1>
        {children}
      </body>
    </html>
  );
}
