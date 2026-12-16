import { useEffect } from 'react'
import type { LegalPage as LegalPageData } from '../data/legalPages'
import { siteUrl } from '../siteUrl'
import { Footer } from './Footer'
import { Header } from './Header'

function setMeta(selector: string, content: string) {
  document.head.querySelector(selector)?.setAttribute('content', content)
}

export function LegalPage({ page }: { page: LegalPageData }) {
  useEffect(() => {
    const url = `${siteUrl}/${page.slug}/`
    document.title = page.title
    setMeta('meta[name="description"]', page.description)
    setMeta('meta[property="og:title"]', page.title)
    setMeta('meta[property="og:description"]', page.description)
    setMeta('meta[property="og:url"]', url)
    setMeta('meta[name="twitter:title"]', page.title)
    setMeta('meta[name="twitter:description"]', page.description)
    document.head.querySelector('link[rel="canonical"]')?.setAttribute('href', url)
  }, [page])

  return (
    <>
      <Header />
      <main className="bg-cream">
        <article className="mx-auto max-w-3xl px-4 py-14 sm:px-6 lg:py-20">
          <nav aria-label="Хлібні крихти" className="text-sm text-ink-muted">
            <a href="/" className="hover:text-ink">Головна</a>
            <span className="px-2" aria-hidden>/</span>
            <span>{page.label}</span>
          </nav>
          <h1 className="mt-6 font-display text-4xl text-ink sm:text-5xl">{page.heading}</h1>
          <div className="mt-10 space-y-8">
            {page.sections.map((section) => (
              <section key={section.heading}>
                <h2 className="font-display text-2xl text-ink">{section.heading}</h2>
                {section.paragraphs.map((paragraph) => (
                  <p key={paragraph} className="mt-3 text-base leading-relaxed text-ink-muted">{paragraph}</p>
                ))}
              </section>
            ))}
          </div>
        </article>
      </main>
      <Footer />
    </>
  )
}
