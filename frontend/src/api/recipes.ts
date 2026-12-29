const API = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export type TagBrief = {
  name: string | null
  emoji: string | null
  color: string | null
}

export type CategoryBrief = {
  id: number
  name: string | null
}

export type RecipeListItem = {
  id: number
  name: string | null
  description: string | null
  estimated_time: number | null
  portions: number | null
  category: CategoryBrief
  tags: TagBrief[]
}

export type PaginatedRecipes = {
  items: RecipeListItem[]
  total: number
  page: number
  page_size: number
  pages: number
}

export type RecipeDetail = RecipeListItem & {
  introduction: string | null
  summary: string | null
  rating_number: number | null
  photo_url: string | null
  ingredients: { name: string | null; amount: number; unit: string }[]
  steps: { step_number: number | null; instructions: string | null }[]
}

export async function fetchRecipes(page: number) {
  const res = await fetch(`${API}/recipes?page=${page}&page_size=10`)
  if (!res.ok) {
    throw new Error('Nie udało się pobrać listy')
  }
  return (await res.json()) as PaginatedRecipes
}

export async function fetchRecipe(id: number) {
  const res = await fetch(`${API}/recipes/${id}`)
  if (!res.ok) {
    throw new Error('Nie udało się pobrać przepisu')
  }
  return (await res.json()) as RecipeDetail
}