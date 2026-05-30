import type { Metadata } from 'next'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'

export const metadata: Metadata = {
  title: 'About — Ominvo',
  description: 'Why we built Ominvo and who it is for.',
}

const GoldDivider = () => (
  <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
)

export default function AboutPage() {
  return (
    <div className="bg-[#0A0A0A] min-h-screen flex flex-col">
      <SiteHeader />

      {/* HERO */}
      <section className="bg-[#0A0A0A] py-24 px-4 text-center">
        <div className="max-w-3xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-4">About Ominvo</p>
          <h1 className="text-4xl md:text-5xl font-serif text-white leading-tight mb-6">
            The same restaurant always comes up when you search. It is not always the best one.
          </h1>
          <p className="text-lg text-gray-400 max-w-2xl mx-auto leading-relaxed">
            That is not an accident. It is a system. Ominvo is built to give the better business a fair chance.
          </p>
        </div>
      </section>

      <GoldDivider />

      {/* THE OBSERVATION */}
      <section className="bg-[#080808] py-20 px-4">
        <div className="max-w-3xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">Where it started</p>
          <h2 className="text-3xl font-serif text-white mb-6">Order food online. Notice who shows up.</h2>
          <p className="text-gray-300 text-base leading-relaxed mb-4">
            Nishanta Dutta started noticing it as a customer. Order food online — the same restaurants dominate the results every time. Shop on Amazon or any marketplace — the top results are not necessarily the best products. They are the ones with the most reviews, the most responses, the most consistent engagement.
          </p>
          <p className="text-gray-300 text-base leading-relaxed mb-4">
            The businesses at the top of the search result are not always there because they are better. They are there because they manage their online presence consistently. Reviews answered within the hour. Every complaint acknowledged. Every compliment thanked. That is not better service — that is a system advantage.
          </p>
          <p className="text-gray-300 text-base leading-relaxed">
            The small restaurant that makes better food loses the search result to the one that figured out Google. Not because the food is worse. Because the owner is in the kitchen instead of managing reviews.
          </p>
        </div>
      </section>

      <GoldDivider />

      {/* THE GAP */}
      <section className="bg-[#0A0A0A] py-20 px-4">
        <div className="max-w-3xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">The gap</p>
          <h2 className="text-3xl font-serif text-white mb-6">
            The best business on the street does not always win online.
          </h2>
          <p className="text-gray-300 text-base leading-relaxed mb-4">
            The salon owner, the dentist, the restaurant founder — they built something real with their hands. They are not marketers. One bad review sits unanswered for a week because they were serving customers all day. A great one never gets acknowledged because they only saw it three days later.
          </p>
          <p className="text-gray-300 text-base leading-relaxed">
            Meanwhile the place down the street — the one that responds to every review within the hour — climbs past them in search. Not because it is better. Because it looks more responsive online. Ominvo exists to close that gap without adding to the owner&apos;s workload.
          </p>
        </div>
      </section>

      <GoldDivider />

      {/* THE NAME */}
      <section className="bg-[#080808] py-20 px-4">
        <div className="max-w-3xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">The name</p>
          <h2 className="text-3xl font-serif text-white mb-6">Every voice. One place.</h2>
          <p className="text-gray-300 text-base leading-relaxed mb-4">
            Ominvo is a compressed form of{' '}
            <em>omni voice</em> — every review, every platform, one place, one voice. The AI does not replace the owner&apos;s voice. It amplifies it.
          </p>
          <p className="text-gray-300 text-base leading-relaxed">
            The gold dot on the O mark is deliberate. It is a notification. The whole brand is built around a single idea: something important is happening to your business right now, and you need to know.
          </p>
        </div>
      </section>

      <GoldDivider />

      {/* THE FOUNDER */}
      <section className="bg-[#0A0A0A] py-20 px-4">
        <div className="max-w-3xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">The founder</p>
          <h2 className="text-3xl font-serif text-white mb-6">
            Built from a customer&apos;s frustration.
          </h2>
          <p className="text-gray-300 text-base leading-relaxed mb-4">
            Nishanta Dutta built Ominvo after noticing the same pattern too many times as a customer — searching for somewhere to eat, something to buy, somewhere to go, and seeing the results dominated by whoever managed their online presence best. Not whoever was actually best.
          </p>
          <p className="text-gray-300 text-base leading-relaxed mb-8">
            Ominvo is the first product under YoursVibe LLC, a Wyoming company. The plan is bigger — a suite of AI-powered tools for small businesses, starting here. The rule is simple: do not build the next thing until this one genuinely helps the businesses it was built for.
          </p>
          <div className="mt-8 pt-8 border-t border-white/[0.06]">
            <p className="text-white font-medium">Nishanta Dutta</p>
            <p className="text-gray-500 text-sm mt-0.5">Founder, Ominvo</p>
            <a
              href="mailto:support@ominvo.com"
              className="inline-block text-[#F5B84B] text-sm mt-2 hover:underline"
            >
              support@ominvo.com
            </a>
          </div>
        </div>
      </section>

      <GoldDivider />

      {/* PRINCIPLES */}
      <section className="bg-[#080808] py-20 px-4">
        <div className="max-w-3xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">What we will not compromise on</p>
          <h2 className="text-3xl font-serif text-white mb-10">A few things we believe.</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {[
              {
                title: 'Your voice, not ours',
                body: 'AI drafts are suggestions. You read every reply before it posts. We will never auto-post on your behalf without your explicit permission.',
              },
              {
                title: 'No fake urgency',
                body: 'We will never tell you spots are running out when they are not, or show you fake social proof. If we say ten beta spots remain, ten beta spots remain.',
              },
              {
                title: 'Honest data',
                body: 'Every statistic on our industry pages comes from a named, dated, public source. We cite BrightLocal, ReviewTrackers, Harvard Business School. Not Ominvo research.',
              },
              {
                title: 'One product, done well',
                body: 'We are not building a CRM, a booking system, or a social media manager. We are building the best review management tool for small businesses. That is the whole plan.',
              },
            ].map((card) => (
              <div
                key={card.title}
                className="bg-[#161616] border border-white/[0.08] rounded-2xl p-6"
              >
                <h3 className="text-white font-semibold mb-2">{card.title}</h3>
                <p className="text-gray-400 text-sm leading-relaxed">{card.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <GoldDivider />

      {/* CTA */}
      <section className="bg-[#0A0A0A] py-24 px-4 text-center">
        <div className="max-w-2xl mx-auto">
          <h2 className="text-3xl font-serif text-white mb-3">Beta launches July 23, 2026.</h2>
          <p className="text-base text-gray-400 mb-8">
            Ten spots. Real businesses. Real reviews. If you run a salon, restaurant, gym, or dental office and want to be in the first cohort, join the waitlist.
          </p>
          <a
            href="/waitlist"
            className="inline-block bg-white text-black font-semibold px-8 py-3 rounded-full hover:bg-gray-100 transition-colors"
          >
            Join the Waitlist
          </a>
          <p className="text-xs text-gray-600 mt-3">
            Questions?{' '}
            <a
              href="mailto:support@ominvo.com"
              className="hover:text-gray-400 transition-colors"
            >
              Email support@ominvo.com
            </a>
          </p>
        </div>
      </section>

      <SiteFooter />
    </div>
  )
}
