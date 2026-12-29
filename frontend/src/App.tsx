import { useEffect, useState } from 'react'
import {
  fetchRecipe,
  fetchRecipes,
  type PaginatedRecipes,
  type RecipeDetail,
  type RecipeListItem,
  type TagBrief,
} from './api/recipes'
import { AppShell } from './components/AppShell'
import { RecipePhoto } from './components/RecipePhoto'
import './styles/recipes.css'

export default function App() {
  const [page, setPage] = useState(1)
  const [retry, setRetry] = useState(0)
  const [list, setList] = useState<PaginatedRecipes | null>(null)
  const [listError, setListError] = useState('')
  const [listLoading, setListLoading] = useState(false)

  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [detail, setDetail] = useState<RecipeDetail | null>(null)
  const [detailError, setDetailError] = useState('')
  const [detailLoading, setDetailLoading] = useState(false)

  // lista
  useEffect(() => {
    if (selectedId != null) return

    async function load() {
      setListLoading(true)
      setListError('')
      try {
        setList(await fetchRecipes(page))
      } catch {
        setListError('Błąd pobierania — sprawdź backend (port 8000).')
      }
      setListLoading(false)
    }
    load()
  }, [page, selectedId, retry])

  // szczegóły
  useEffect(() => {
    if (selectedId == null) {
      setDetail(null)
      return
    }

    const id = selectedId
    async function load() {
      setDetailLoading(true)
      setDetailError('')
      try {
        setDetail(await fetchRecipe(id))
      } catch {
        setDetailError('Nie udało się wczytać przepisu.')
      }
      setDetailLoading(false)
    }
    load()
  }, [selectedId])

  if (selectedId != null) {
    return (
      <AppShell>
        <div className="sk-detail-page">
          <button
            type="button"
            className="sk-back-link"
            onClick={() => setSelectedId(null)}
          >
            <span className="material-symbols-outlined">arrow_back</span>
            Wróć do przepisów
          </button>
          {detailLoading && <p>Ładowanie…</p>}
          {detailError && <p className="sk-error">{detailError}</p>}
          {detail && <Szczegoly przepis={detail} />}
        </div>
      </AppShell>
    )
  }

  return (
    <AppShell>
      <h1 className="sk-display">Moje przepisy</h1>
      <p className="sk-lead sk-muted">
        Przepisy z bazy (seed). Kliknij kartę, żeby zobaczyć składniki i kroki.
      </p>

      {list && (
        <p className="sk-count">
          {list.total} {list.total === 1 ? 'przepis' : 'przepisów'}
        </p>
      )}

      {listLoading && <p>Ładowanie…</p>}
      {listError && (
        <p className="sk-error">
          {listError}{' '}
          <button type="button" onClick={() => setRetry((n) => n + 1)}>
            odśwież
          </button>
        </p>
      )}

      {list && (
        <>
          <section className="sk-recipe-grid">
            {list.items.map((item) => (
              <Karta
                key={item.id}
                item={item}
                onClick={() => setSelectedId(item.id)}
              />
            ))}
          </section>
          {list.pages > 1 && (
            <div className="sk-pagination">
              <button
                type="button"
                className="sk-btn sk-btn--secondary"
                disabled={page <= 1}
                onClick={() => setPage(page - 1)}
              >
                Poprzednia
              </button>
              <span>
                {page} / {list.pages}
              </span>
              <button
                type="button"
                className="sk-btn sk-btn--secondary"
                disabled={page >= list.pages}
                onClick={() => setPage(page + 1)}
              >
                Następna
              </button>
            </div>
          )}
        </>
      )}
    </AppShell>
  )
}

function Karta({
  item,
  onClick,
}: {
  item: RecipeListItem
  onClick: () => void
}) {
  return (
    <button type="button" className="sk-recipe-card" onClick={onClick}>
      <div className="sk-recipe-card-media">
        <RecipePhoto photoUrl={null} alt={item.name || ''} />
      </div>
      <div className="sk-recipe-card-body">
        <h2 className="sk-card-title">{item.name}</h2>
        {item.estimated_time != null && (
          <p className="sk-card-meta">
            <span className="material-symbols-outlined sk-icon-sm">schedule</span>
            {item.estimated_time} min
          </p>
        )}
        <Tagi kategoria={item.category.name} tagi={item.tags} />
      </div>
    </button>
  )
}

function Szczegoly({ przepis }: { przepis: RecipeDetail }) {
  const opis =
    przepis.introduction || przepis.description || przepis.summary || ''

  return (
    <>
      <section className="sk-detail-hero">
        <div className="sk-detail-hero-media">
          <RecipePhoto photoUrl={przepis.photo_url} alt={przepis.name || ''} />
        </div>
        <div className="sk-detail-hero-text">
          <Tagi kategoria={przepis.category.name} tagi={przepis.tags} />
          <h1 className="sk-display">{przepis.name}</h1>
          {opis && <p className="sk-body-lg sk-muted">{opis}</p>}
          <div className="sk-detail-stats">
            {przepis.estimated_time != null && (
              <span>{przepis.estimated_time} min</span>
            )}
            {przepis.portions != null && (
              <span>{przepis.portions} porcji</span>
            )}
          </div>
        </div>
      </section>

      <section className="sk-detail-columns">
        <article className="sk-card">
          <h2 className="sk-headline-md">Składniki</h2>
          <ul className="sk-ingredients-list">
            {przepis.ingredients.map((s, i) => (
              <li key={i}>
                <span>{s.name}</span>
                <span className="sk-ing-qty">
                  {s.amount} {s.unit}
                </span>
              </li>
            ))}
          </ul>
        </article>
        <div>
          <h2 className="sk-headline-lg">Przygotowanie</h2>
          <ol className="sk-steps-list">
            {przepis.steps.map((k, i) => (
              <li key={i} className="sk-step-card">
                <span className="sk-step-num">{k.step_number ?? i + 1}</span>
                <p>{k.instructions}</p>
              </li>
            ))}
          </ol>
        </div>
      </section>
    </>
  )
}

function Tagi({
  kategoria,
  tagi,
}: {
  kategoria: string | null
  tagi: TagBrief[]
}) {
  return (
    <div className="sk-tags">
      {kategoria && <span className="sk-tag sk-tag--primary">{kategoria}</span>}
      {tagi.map((t) => (
        <span key={t.name} className="sk-tag sk-tag--neutral">
          {t.emoji} {t.name}
        </span>
      ))}
    </div>
  )
}