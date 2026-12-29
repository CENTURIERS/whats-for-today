import type { ReactNode } from 'react'

export function AppShell({ children }: { children: ReactNode }) {
  return (
    <div className="sk-app">
      <header className="sk-header">
        <div className="sk-header-inner">
          <div className="sk-header-start">
            <a className="sk-brand" href="#">
              <span className="sk-brand-icon">
                <span className="material-symbols-outlined">menu_book</span>
              </span>
              <span className="sk-brand-name">Smaczna Książka</span>
            </a>
            <nav className="sk-nav">
              <a className="sk-nav-link sk-nav-link--active" href="#">
                Moje przepisy
              </a>
              <a className="sk-nav-link" href="#planer">
                Planer tygodnia
              </a>
              <a className="sk-nav-link" href="#zakupy">
                Lista zakupów
              </a>
            </nav>
          </div>
          <div className="sk-user-chip">
            <span className="sk-user-avatar">SK</span>
            <span className="sk-user-name">Gość</span>
          </div>
        </div>
      </header>
      <main className="sk-main">{children}</main>
    </div>
  )
}