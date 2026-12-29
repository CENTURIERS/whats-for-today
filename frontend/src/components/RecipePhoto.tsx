type Props = {
  photoUrl: string | null
  alt: string
}

export function RecipePhoto({ photoUrl, alt }: Props) {
  if (photoUrl) {
    return <img src={photoUrl} alt={alt} className="sk-recipe-photo-img" />
  }
  return (
    <div className="sk-recipe-photo-placeholder">
      <span className="material-symbols-outlined">restaurant</span>
    </div>
  )
}