import "./globals.css";
import Providers from "./providers";

export const metadata = { title: "AI Study Companion" };

// The root layout: dark gradient background, wraps every page in Providers
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gradient-to-br from-slate-950 via-indigo-950 to-slate-900 text-slate-100">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}