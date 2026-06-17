import type { Metadata } from 'next'
import Link from 'next/link'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'

export const metadata: Metadata = {
  title: 'The Review Reply Playbook — Ominvo',
  description: 'How review replies move revenue. A working playbook with bad/better reply examples for salons, restaurants, gyms, dental, med spas, auto services, and home services.',
}

const GRADIENT_HEADING = {
  background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
  WebkitBackgroundClip: 'text' as const,
  backgroundClip: 'text' as const,
  color: 'transparent' as const,
}

const NAV_ITEMS = [
  { id: 'why-replies', label: 'Why replies move revenue' },
  { id: 'framework', label: 'The reply framework' },
  { id: 'ladder', label: 'The reply ladder' },
  { id: 'salons', label: 'Salons & Barbers' },
  { id: 'restaurants', label: 'Restaurants & Cafes' },
  { id: 'gyms', label: 'Gyms & Studios' },
  { id: 'dental', label: 'Dental Offices' },
  { id: 'med-spas', label: 'Med Spas' },
  { id: 'auto', label: 'Auto Services' },
  { id: 'home', label: 'Home Services' },
  { id: 'never', label: 'What never to do' },
  { id: 'ai', label: 'When AI helps' },
  { id: 'short', label: 'The short version' },
]

export default function ReviewReplyPlaybookPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-12 sm:pb-16">
        <div className="max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">Playbook</p>
          <h1 className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-5" style={GRADIENT_HEADING}>
            The Review Reply Playbook
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto">
            How replies move revenue. With examples, for the seven kinds of businesses we serve.
          </p>
        </div>
      </section>

      {/* GOLD DIVIDER */}
      <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
        <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
      </div>

      {/* MAIN — sticky sidebar + content */}
      <div className="px-4 sm:px-6 md:px-12 py-16">
        <div className="max-w-6xl mx-auto md:grid md:grid-cols-[220px_1fr] md:gap-12">

          <aside className="hidden md:block">
            <nav className="sticky top-24 space-y-2 text-sm">
              {NAV_ITEMS.map(item => (
                <a key={item.id} href={`#${item.id}`} className="block text-gray-400 hover:text-white transition-colors py-1">
                  {item.label}
                </a>
              ))}
            </nav>
          </aside>

          <div className="max-w-3xl space-y-20">

            {/* SECTION: why-replies */}
            <section id="why-replies">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                Why replies move revenue (not just ratings)
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">Most owners think of review replies as customer service. They aren&apos;t. They&apos;re sales.</p>
              <p className="text-gray-400 leading-relaxed mb-4">Every reply you write is read by people who haven&apos;t decided yet — people looking at your listing right now, comparing it to the one two blocks down. The reply isn&apos;t for the person who left the review. It&apos;s for the next ten people deciding whether to call you or call someone else.</p>
              <p className="text-gray-400 leading-relaxed mb-4">A few numbers that frame this.</p>
              <p className="text-gray-400 leading-relaxed mb-4">97% of customers read reviews before visiting a local business (BrightLocal, 2024). Of those reviews, the negative ones get the most attention — people scroll past the five-stars to find out what goes wrong. Your reply is the first thing they read after the complaint.</p>
              <p className="text-gray-400 leading-relaxed mb-4">63% of one-to-three-star reviews never receive a reply from the owner (ReviewTrackers, 2024). That silence is louder than the complaint. It tells the next reader: &apos;this owner either didn&apos;t notice, didn&apos;t care, or didn&apos;t know what to say.&apos;</p>
              <p className="text-gray-400 leading-relaxed mb-4">41% of customers are more likely to return to a business if the owner responded to their review (Harvard Business Review). Businesses that actively respond see 35% more revenue than those that don&apos;t (Womply Research).</p>
              <p className="text-gray-400 leading-relaxed mb-4">The math is simple. A customer who walks past a negative-with-no-reply is a customer you lost without ever meeting. A customer who reads the same negative review followed by a calm, specific, honest reply is a customer who&apos;s now leaning toward you, not away.</p>
              <p className="text-gray-400 leading-relaxed mb-4">That&apos;s the lens for this playbook. Every reply is doing one of two things: protecting future revenue, or growing it. If a reply isn&apos;t doing one of those, it&apos;s filler.</p>
            </section>

            {/* SECTION: framework */}
            <section id="framework">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                The reply framework
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">Every good reply does three things, in this order: <strong className="text-gray-300">acknowledge, address, invite forward</strong>.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Acknowledge</strong> specifically. Not &apos;we appreciate your feedback.&apos; Acknowledge what they actually said — name the thing. If they said the haircut was uneven, the word &apos;uneven&apos; goes in your first sentence. If they said the wait was 45 minutes, the number 45 goes in your first sentence. This proves you read it.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Address</strong> the substance. For a five-star review, this is gratitude that&apos;s specific — &apos;thanks for trusting us with your son&apos;s first cut&apos; beats &apos;thanks for the kind words&apos; every time. For a critical review, this is your honest response: a brief apology for what&apos;s true, a calm explanation where it&apos;s needed, never an argument over facts, never an excuse that sounds like blame.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Invite forward.</strong> Give them a next step. For a happy customer: &apos;we&apos;d love to see you again — ask for Maria, she remembers your color.&apos; For an unhappy one: &apos;I&apos;d like to make it right — would you call the shop this week and ask for me directly?&apos; Never push the whole conversation into private email without saying something publicly first. The public reply is the one your next ten customers will read.</p>
              <p className="text-gray-400 leading-relaxed mb-4">Three beats. Acknowledge, address, invite forward. Every reply in this playbook follows that structure. Yours should too.</p>
            </section>

            {/* SECTION: ladder */}
            <section id="ladder">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                The reply ladder by star rating
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">The framework stays the same. The weight shifts.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Five stars.</strong> Your job is to thank the reviewer in a way that makes the next reader want to be them. Name the specific thing the reviewer mentioned. If they named a staff member, name that staff member back. Short is fine — three sentences is plenty.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Four stars.</strong> Treat as positive but acknowledge the friction. Four-star reviewers usually mention one specific thing that wasn&apos;t perfect. Name it, briefly address it, then thank them for the rest. Don&apos;t apologize for the four stars — that reads desperate.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Three stars.</strong> This is the hardest tier. Three-star reviewers often write the most useful reviews — balanced, specific, fixable. Treat them like consultants. Pick the one thing they raised that you can speak to honestly, address it directly, and thank them for taking the time to write something specific. Most three-star reviewers come back if they feel heard.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Two stars.</strong> Calm and short wins. Two-star reviewers are usually trying to warn other customers. Don&apos;t argue. Acknowledge, briefly address the substance, offer one private path forward. Two or three sentences total — anything longer reads as defensive.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">One star.</strong> Highest stakes, lowest word count. Whatever you write here will be read by every prospect for the next year. Acknowledge the situation calmly, never argue facts in public, never reveal anything about the customer&apos;s visit, and give them one specific way to reach you directly. Sometimes the best one-star reply is two sentences. Sometimes the customer is wrong and you still reply this way, because the audience isn&apos;t the customer — it&apos;s everyone else.</p>
            </section>

            {/* SECTION: salons */}
            <section id="salons">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                <Link href="/industries/salons" className="hover:underline decoration-[#F5B84B]/40 underline-offset-4">Salons &amp; Barbers</Link>
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">Your next client is reading your reviews right now. 78% of new salon clients check Google reviews before booking (Zenoti, 2024). Most of them won&apos;t book if the most recent review is a one-star with no reply. Every unanswered haircut complaint is a haircut a competitor is about to book instead.</p>
              <p className="text-gray-400 leading-relaxed mb-4">What you&apos;re protecting: the next booking. The lifetime value of one regular client is dozens of cuts, color appointments, and referrals — losing one because a stranger read an unanswered review and bounced is the most expensive kind of churn.</p>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Maria did my balayage exactly how I wanted. Couldn&apos;t be happier.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Thanks so much for the kind words! We really appreciate your business and hope to see you again soon!</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">So glad Maria nailed it — she&apos;s been refining her balayage technique all year and it shows. We&apos;ll let her know. Come back in 8–10 weeks for the touch-up.</p>
                <p className="text-sm text-gray-500 mt-4 italic">The better reply names Maria, names the service, gives a specific return window. The next reader sees a salon that knows its stylists by name and treats clients like regulars.</p>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Came in for a trim and got way more taken off than I asked for. Stylist seemed rushed.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">We&apos;re so sorry to hear this! We always strive for excellence. Please email us at info@oursalon.com.</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">I&apos;m sorry the length isn&apos;t what you asked for — that&apos;s on us, and I&apos;d like to make it right. Can you call the shop this week and ask for Jess? We&apos;ll get you back in for a fix-up at no charge.</p>
                <p className="text-sm text-gray-500 mt-4 italic">The better reply admits what&apos;s true (&apos;that&apos;s on us&apos;), offers a concrete fix, and gives a specific human to ask for. No defensive language. No corporate &apos;strive for excellence.&apos; The next reader sees an owner who handles problems directly.</p>
              </div>
            </section>

            {/* SECTION: restaurants */}
            <section id="restaurants">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                <Link href="/industries/restaurants" className="hover:underline decoration-[#F5B84B]/40 underline-offset-4">Restaurants &amp; Cafes</Link>
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">The table they never booked started with a review you never saw. Star ratings matter more in restaurants than almost anywhere else: a one-star increase on Yelp drives 5–9% more revenue (Harvard Business School, Luca 2016). The flip side is the silent loss — every unanswered &apos;service was slow&apos; review is a reservation that quietly went somewhere else.</p>
              <p className="text-gray-400 leading-relaxed mb-4">What you&apos;re protecting: covers tomorrow night. The reservation a stranger doesn&apos;t make today doesn&apos;t show up as a missed call — it shows up as an empty two-top at 7:45 PM.</p>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Best carbonara in the neighborhood. Server was great too.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Thank you for the kind review! We hope to see you again soon!</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">Carbonara is Chef Luca&apos;s grandmother&apos;s recipe — he&apos;ll be thrilled. Ask for Sam next time, sounds like he took good care of you. We&apos;ve got a new bone-in ribeye on the fall menu starting next week.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Names the dish, the chef, the server, and gives the reader something to come back for. Three lines do the work of a full sales pitch.</p>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Food was great but we waited 45 minutes for a table even though we had a 7pm reservation.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Thanks for your feedback! We apologize for the wait and hope you&apos;ll give us another chance.</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">45 minutes past your reservation is too long — I&apos;m sorry. We had a larger party that ran over and we should have given you a better update at the bar. Glad the food landed. If you book again, mention this reply and we&apos;ll have a glass of wine waiting.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Acknowledges the specific number (45). Briefly explains without making it the customer&apos;s problem. Gives a concrete reason to return.</p>
              </div>
            </section>

            {/* SECTION: gyms */}
            <section id="gyms">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                <Link href="/industries/gyms" className="hover:underline decoration-[#F5B84B]/40 underline-offset-4">Gyms &amp; Studios</Link>
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">92% of members check Google reviews before joining a gym (fitness industry research, 2025). Membership is a high-friction decision — people are signing up for a year of monthly charges, not buying a coffee. One bad review with no reply is enough to make a prospect close the tab.</p>
              <p className="text-gray-400 leading-relaxed mb-4">What you&apos;re protecting: member acquisition. The cost of getting one new member through the door is measured in months of marketing spend; the cost of a public unanswered complaint is the same prospect deciding to try the studio down the street instead.</p>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Best HIIT class in the city. Coach Mike pushes you but in a good way.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Thank you for the great review! We work hard for our members!</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">Mike will love hearing this. He&apos;s been adding new circuits to the Tuesday class — try it if you haven&apos;t yet. Bring a friend next time, first class is on us.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Names Mike. References a specific class. Plants a referral hook without being pushy.</p>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Cancelled my membership and they kept charging me for three months.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">We have no record of a cancellation request. Please contact us to resolve.</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">I&apos;m sorry — billing after cancellation is unacceptable. I&apos;d like to look into your account directly and refund whatever was charged after your request. Please call the studio and ask for me (the owner) by name.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Never argues facts in public, even if the customer is wrong about the cancellation date. The next reader doesn&apos;t know who&apos;s right — but they see an owner who refunds first and asks questions in private. That&apos;s the reputation worth protecting.</p>
              </div>
            </section>

            {/* SECTION: dental */}
            <section id="dental">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                <Link href="/industries/dental" className="hover:underline decoration-[#F5B84B]/40 underline-offset-4">Dental Offices</Link>
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">83% of patients Google a dentist before booking (Dentaly.org, 2023). Dental is also where replies require the most care — HIPAA and patient privacy mean you can never confirm someone was a patient, never discuss treatment details, never reveal anything that wasn&apos;t already public in the review.</p>
              <p className="text-gray-400 leading-relaxed mb-4">What you&apos;re protecting: new patient acquisition. The lifetime value of one new patient — cleanings, fillings, possibly a crown or implant down the line — runs into the thousands. Losing one because a prospect bounced on an unanswered complaint is the most expensive review silence in any industry on this page.</p>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Dr. Patel made my crown feel easy. Front desk was super friendly.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Thank you so much! We strive for excellence in patient care!</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">Thank you for taking the time to write this. Dr. Patel will appreciate hearing it. We&apos;ll pass it on to the front desk team too. See you at your six-month check-up.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Short, warm, names what the reviewer named. Doesn&apos;t confirm any specific treatment beyond what the reviewer already shared publicly.</p>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Felt rushed at my last cleaning. Hygienist barely talked to me.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">We&apos;re so sorry you felt rushed. Our hygienists have been very busy lately.</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">I&apos;m sorry your visit didn&apos;t feel right. A cleaning shouldn&apos;t feel rushed. I&apos;d appreciate the chance to learn more — please call the office and ask for our practice manager so we can make sure your next visit is different.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Acknowledges the feeling without confirming the visit happened (HIPAA-safe). Doesn&apos;t blame the hygienist or other patients. Gives one specific contact path forward.</p>
              </div>
            </section>

            {/* SECTION: med-spas */}
            <section id="med-spas">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                <Link href="/industries/med-spas" className="hover:underline decoration-[#F5B84B]/40 underline-offset-4">Med Spas</Link>
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">66% of med spa clients check reviews before booking a treatment (Zenoti 2024 Medspa Survey). Med spas operate in the highest-stakes review category covered here: clients are making decisions about their face, their body, their money — usually all three at once.</p>
              <p className="text-gray-400 leading-relaxed mb-4">What you&apos;re protecting: high-ticket bookings and trust. A single laser treatment, filler package, or body contouring session is often $500–$3,000. Replies here have to be medically careful — never claim outcomes, never argue about expectations, never share anything that could be read as medical advice.</p>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;My results from the Hydrafacial were amazing. Best skin I&apos;ve had in years.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Thank you! We love hearing this!</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">So glad your skin is feeling great. Our team takes a lot of pride in our facial protocols. We&apos;ll see you at your next session — the cooler months are a good time to layer in our brightening serum.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Validates the experience without making a medical claim. Suggests a next step that&apos;s clinically reasonable.</p>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Paid $800 for fillers and didn&apos;t see any difference.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Filler results vary based on metabolism. We can&apos;t guarantee outcomes.</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">I&apos;m sorry your results didn&apos;t meet your expectations. I&apos;d like to schedule a follow-up consultation at no charge so we can review your treatment together. Please call the spa and ask for me directly.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Doesn&apos;t argue science in public. Doesn&apos;t reveal anything about the treatment. Offers one private path. Next reader sees a med spa that handles concerns personally, not defensively.</p>
              </div>
            </section>

            {/* SECTION: auto */}
            <section id="auto">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                <Link href="/industries/auto-services" className="hover:underline decoration-[#F5B84B]/40 underline-offset-4">Auto Services</Link>
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">Your shop does honest work. Your reviews should say so. 68% of customers check reviews before choosing an auto service (GuaranteedRemovals.com, 2024). Auto is the industry where customers come in already braced for being upsold or ripped off — your replies are the first signal that your shop isn&apos;t either.</p>
              <p className="text-gray-400 leading-relaxed mb-4">What you&apos;re protecting: trust at the moment of decision. People defer mechanic visits until they have to choose; when they finally search, they pick the shop that reads as honest. Your replies are the honesty test.</p>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;These guys diagnosed my AC issue in 20 minutes and charged me half what the dealer quoted.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Thanks for choosing us! We try to be honest!</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">Glad we caught it fast. AC compressors on your model can be misdiagnosed at the dealer — that&apos;s why we run the pressure test first. Bring it back for the oil change when you&apos;re due, we&apos;ll keep the same straight-talk.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Names the specific issue, explains a piece of the shop&apos;s process, and gives a return reason.</p>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Brought my car in for a brake check, ended up paying for things I didn&apos;t ask for.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">All work was authorized by you before completion. Please review your invoice.</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">I&apos;m sorry the visit felt that way — that&apos;s not how we want any customer to leave. I&apos;d like to walk through the invoice with you personally and see where we missed clear communication. Call the shop and ask for the owner.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Doesn&apos;t argue the authorization. The next reader sees a shop where the owner answers the phone for problem invoices.</p>
              </div>
            </section>

            {/* SECTION: home */}
            <section id="home">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                <Link href="/industries/home-services" className="hover:underline decoration-[#F5B84B]/40 underline-offset-4">Home Services</Link>
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">They called the other guy because his reviews answered back. 87% of home services customers check Google reviews before hiring (BrightLocal, 2024). Plumbing, HVAC, electrical, roofing — these are emergency-or-soon decisions, and the customer is choosing between three or four options on a phone screen at 9 AM on a Saturday.</p>
              <p className="text-gray-400 leading-relaxed mb-4">What you&apos;re protecting: the next dispatch call. The customer scrolling reviews at 9:03 AM is the same one calling a competitor by 9:08 AM if your last one-star sits unanswered.</p>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Showed up on time, fixed the leak in an hour, fair price. Will use again.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Thank you for choosing us!</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">Glad we got that leak buttoned up fast. On-time matters — we route every call by zip so we don&apos;t waste your morning. Keep our number for the next one.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Brief, specific, and reinforces a real operational detail (routing by zip).</p>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 my-6">
                <p className="text-xs uppercase tracking-wide text-gray-500 mb-2">Customer review</p>
                <p className="text-gray-300 italic mb-4">&ldquo;Tech was great but the quote was way higher than I expected.&rdquo;</p>
                <p className="text-xs uppercase tracking-wide text-red-400/70 mb-2 mt-4">Bad reply</p>
                <p className="text-gray-400 mb-4 border-l-2 border-red-500/30 pl-4">Pricing reflects parts and labor costs.</p>
                <p className="text-xs uppercase tracking-wide text-[#F5B84B] mb-2 mt-4">Better reply</p>
                <p className="text-gray-300 border-l-2 border-[#F5B84B]/50 pl-4">Glad the tech was solid — we hire for that. Quote sticker shock is fair feedback. If you&apos;d like, call the office and we&apos;ll walk through the line items together so the next one doesn&apos;t surprise you.</p>
                <p className="text-sm text-gray-500 mt-4 italic">Acknowledges what worked, owns the pricing concern without being defensive, gives a clear path to clear it up.</p>
              </div>
            </section>

            {/* SECTION: never */}
            <section id="never">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                What never to do
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">Some rules don&apos;t bend.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Never argue facts in public.</strong> Even if the customer is wrong about the date, the price, the order, or the cancellation, the public reply is read by people who don&apos;t know the truth — they only see the tone. An owner who argues looks worse than an owner who absorbs and redirects.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Never reveal customer information.</strong> Don&apos;t confirm whether someone was a customer if they didn&apos;t say so. Don&apos;t name what they bought, ate, or had done. For regulated industries (dental, medical, legal), this is a compliance issue. For everyone else, it&apos;s a basic decency line — and prospects notice when you cross it.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Never copy-paste replies.</strong> Identical &apos;thank you for the kind words!&apos; replies across twenty five-star reviews is worse than no reply. It signals automation without thought and tells the next reader you don&apos;t actually read what people write. Even with AI assistance — and especially with it — each reply should reference the specific review.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Never push everything to private email without a public acknowledgment.</strong> &apos;Please contact us at info@...&apos; with nothing else is the most common bad reply on the internet. It makes the customer feel dismissed and the next reader feel ignored. Acknowledge publicly first, then offer the private path.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Never go silent on one-stars.</strong> A one-star with no reply is permanent and visible. A one-star with a calm, short, professional reply softens it for every future reader. The cost of silence is higher than the cost of writing two sentences.</p>
              <p className="text-gray-400 leading-relaxed mb-4"><strong className="text-gray-300">Never sound like a press release.</strong> &apos;We strive for excellence.&apos; &apos;Your feedback is invaluable.&apos; &apos;We are committed to providing world-class service.&apos; This language is invisible to customers because every business uses it. Specificity is the entire game.</p>
            </section>

            {/* SECTION: ai */}
            <section id="ai">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                When AI helps (and when it doesn&apos;t)
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">AI is good at: speed, consistency, drafting from the framework, beating writer&apos;s block on the hard ones. If you&apos;re reading a one-star at 11 PM and don&apos;t know where to start, a well-prompted AI draft gets you to &apos;acknowledge, address, invite forward&apos; in under a minute. That alone is worth it.</p>
              <p className="text-gray-400 leading-relaxed mb-4">AI is not good at: replacing your judgment on sensitive complaints, knowing your staff, knowing what your menu actually serves, knowing what&apos;s policy at your shop versus what&apos;s flexible. AI can draft. You decide what to ship.</p>
              <p className="text-gray-400 leading-relaxed mb-4">The examples in this playbook show what a finished reply looks like after you&apos;ve edited the AI&apos;s draft with your own specifics — staff names, menu items, operational details Ominvo doesn&apos;t know about your shop. The AI gets you from blank page to acknowledge-address-invite-forward in under a minute. You add the parts only you can add.</p>
              <p className="text-gray-400 leading-relaxed mb-4">That&apos;s the entire posture behind how Ominvo works. Every reply Ominvo drafts lands in your dashboard first — you read it, edit it, post it. Auto-post is opt-in, and even then it&apos;s limited to ratings you choose (most owners enable it for five-stars and review the rest by hand). The AI is a starting point, not a stand-in.</p>
              <p className="text-gray-400 leading-relaxed mb-4">More on the <Link href="/features/ai-replies" className="text-[#F5B84B] hover:underline">AI Replies feature</Link>.</p>
            </section>

            {/* SECTION: short */}
            <section id="short">
              <h2 className="font-serif text-3xl sm:text-4xl mb-6" style={GRADIENT_HEADING}>
                The short version
              </h2>
              <p className="text-gray-400 leading-relaxed mb-4">Replies are not customer service. They&apos;re sales, read by people deciding whether to choose you.</p>
              <p className="text-gray-400 leading-relaxed mb-4">Use the framework: acknowledge, address, invite forward.</p>
              <p className="text-gray-400 leading-relaxed mb-4">Be specific. Name people, name details, name the next step.</p>
              <p className="text-gray-400 leading-relaxed mb-4">Never argue in public. Never copy-paste. Never go silent on a one-star.</p>
              <p className="text-gray-400 leading-relaxed mb-4">If you want help drafting them faster without losing the voice, <Link href="/pricing" className="text-[#F5B84B] hover:underline">see how Ominvo handles replies</Link>.</p>
            </section>

          </div>
        </div>
      </div>

      <SiteFooter />
    </div>
  )
}
