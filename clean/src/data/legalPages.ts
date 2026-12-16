import data from './pages.json'

export type LegalPage = {
  slug: string
  label: string
  title: string
  description: string
  heading: string
  updated: string
  sections: Array<{ heading: string; paragraphs: string[] }>
}

export const legalPages = data.legal as LegalPage[]

export const legalPageBySlug = Object.fromEntries(legalPages.map((page) => [page.slug, page])) as Record<string, LegalPage>

export const privacyPath = `/${legalPages[0].slug}/`
export const termsPath = `/${legalPages[1].slug}/`
