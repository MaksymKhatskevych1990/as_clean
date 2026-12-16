import data from './pages.json'

export type ServicePage = {
  slug: string
  serviceName: string
  title: string
  description: string
  eyebrow: string
  heading: string
  lead: string
  price: string
  priceAmount: number | null
  priceUnit: string | null
  updated: string
  image: string
  imageAlt: string
  included: string[]
  suitableFor: string[]
  faq: Array<{ question: string; answer: string }>
}

export const servicePages = data.services as ServicePage[]

export const servicePageBySlug = Object.fromEntries(servicePages.map((page) => [page.slug, page])) as Record<string, ServicePage>

const serviceSlugByTitle: Record<string, string> = Object.fromEntries(
  servicePages.map((page) => [page.serviceName, page.slug]),
)

export function servicePageHref(title: string) {
  const slug = serviceSlugByTitle[title]
  return slug ? `/${slug}/` : undefined
}
