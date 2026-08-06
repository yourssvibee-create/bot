export type StatCard = {
  number: string
  label: string
  source: string
  context: string
}

export type ChartDataPoint = {
  year?: string
  label?: string
  value: number
}

export type DonutSegment = {
  name: string
  value: number
  color: string
}

export type IndustryData = {
  slug: string
  name: string
  heroHeadline: string
  heroSubline: string
  heroStat: string
  heroStatSource: string
  statCards: [StatCard, StatCard, StatCard]
  barChart1: {
    title: string
    subtitle: string
    data: ChartDataPoint[]
    source: string
    unit: string
    xKey?: string
  }
  barChart2: {
    title: string
    subtitle: string
    data: ChartDataPoint[]
    source: string
    unit: string
    xKey?: string
  }
  donut: {
    title: string
    subtitle: string
    data: DonutSegment[]
    source: string
  }
  responseExpectation: {
    title: string
    data: ChartDataPoint[]
    source: string
    unit: string
  }
  fixes: [
    { icon: string; headline: string; body: string },
    { icon: string; headline: string; body: string },
    { icon: string; headline: string; body: string }
  ]
  ctaHeadline: string
  ctaSubline: string
}

const PLACEHOLDER: IndustryData = {
  slug: '',
  name: '',
  heroHeadline: 'Coming soon.',
  heroSubline: '',
  heroStat: '',
  heroStatSource: '',
  statCards: [
    { number: '-', label: '-', source: '-', context: '-' },
    { number: '-', label: '-', source: '-', context: '-' },
    { number: '-', label: '-', source: '-', context: '-' },
  ],
  barChart1: { title: '', subtitle: '', data: [], source: '', unit: '%' },
  barChart2: { title: '', subtitle: '', data: [], source: '', unit: '%' },
  donut: { title: '', subtitle: '', data: [], source: '' },
  responseExpectation: { title: '', data: [], source: '', unit: '%' },
  fixes: [
    { icon: 'Bell', headline: '', body: '' },
    { icon: 'MessageSquare', headline: '', body: '' },
    { icon: 'TrendingUp', headline: '', body: '' },
  ],
  ctaHeadline: '',
  ctaSubline: '',
}

export const INDUSTRY_DATA: Record<string, IndustryData> = {
  salons: {
    slug: 'salons',
    name: 'Salons & Barbers',
    heroHeadline: 'Your next client is reading your reviews right now.',
    heroSubline: 'Most salon owners find out about a bad review days after it was posted. By then, three potential clients have already booked somewhere else.',
    heroStat: '78%',
    heroStatSource: 'of customers check reviews before booking a salon — Zenoti 2024 Salon & Spa Consumer Survey',
    statCards: [
      {
        number: '78%',
        label: 'check reviews before booking',
        source: 'Zenoti 2024 Salon & Spa Consumer Survey',
        context: 'Your online reputation is the first appointment your client keeps — before they ever walk through the door.',
      },
      {
        number: '49%',
        label: 'only consider salons with 4.5★ or higher',
        source: 'Zenoti 2024 Salon & Spa Consumer Survey',
        context: 'Half your potential clients have already ruled you out before reading a single review if your average dips below 4.5.',
      },
      {
        number: '65%',
        label: 'of negative reviews get no response',
        source: 'SOCi Local Visibility Index 2023',
        context: 'Most salon owners never see the bad review. The client who left it does — and so does everyone searching for your business.',
      },
    ],
    barChart1: {
      title: 'Clients checking reviews before booking',
      subtitle: 'How consumer review behaviour has evolved 2023–2025',
      data: [
        { year: '2023', value: 76 },
        { year: '2024', value: 75 },
        { year: '2025', value: 71 },
      ],
      source: 'BrightLocal Local Consumer Review Survey 2023, 2024, 2025',
      unit: '%',
    },
    barChart2: {
      title: 'Salon clients requiring 4.5★ or higher',
      subtitle: 'The star rating bar keeps rising year over year',
      data: [
        { year: '2023', value: 43 },
        { year: '2024', value: 49 },
        { year: '2025', value: 31 },
      ],
      source: 'Zenoti Salon & Spa Consumer Survey 2023, 2024; BrightLocal LCRS 2025',
      unit: '%',
    },
    donut: {
      title: 'What clients do after an unanswered bad review',
      subtitle: 'The cost of silence — where unhappy salon clients go',
      data: [
        { name: 'Book a competitor', value: 45, color: '#ef4444' },
        { name: 'Never return', value: 30, color: '#f97316' },
        { name: 'Tell friends & family', value: 15, color: '#eab308' },
        { name: 'Update their review later', value: 10, color: '#22c55e' },
      ],
      source: 'ReviewTrackers 2022 Online Reviews Survey; BrightLocal LCRS 2024',
    },
    responseExpectation: {
      title: 'Clients expecting a response within one week',
      data: [
        { year: '2023', value: 34 },
        { year: '2024', value: 34 },
        { year: '2025', value: 63 },
      ],
      source: 'BrightLocal Local Consumer Review Survey 2023, 2024, 2025',
      unit: '%',
    },
    fixes: [
      {
        icon: 'Bell',
        headline: 'Know the moment a review lands',
        body: 'Ominvo alerts you the instant a new Google review posts — before the client who left it has closed their phone. You respond while it still matters.',
      },
      {
        icon: 'MessageSquare',
        headline: 'Reply in your voice, not a template',
        body: 'Four AI tones built for how real salon owners talk. Professional, friendly, apologetic, or straight to the point. No corporate speak, no placeholders.',
      },
      {
        icon: 'TrendingUp',
        headline: 'Your rating directly fills your chairs',
        body: 'Salons that respond to reviews get higher ratings over time. A stronger average means more clients who previously filtered you out now see you first.',
      },
    ],
    ctaHeadline: 'Your reputation is being built right now — with or without you.',
    ctaSubline: 'Built for salons — every Google review answered without lifting a finger. Meta, Trustpilot, and Yelp next.',
  },
  restaurants: {
    slug: 'restaurants',
    name: 'Restaurants & Cafes',
    heroHeadline: 'The table they never booked started with a review you never saw.',
    heroSubline: 'A diner reads three reviews, sees an unanswered complaint, and books the place down the street. You never even knew the review was there.',
    heroStat: '5–9%',
    heroStatSource: 'revenue change per one-star rating move for independent restaurants — Harvard Business School, Michael Luca, 2016',
    statCards: [
      {
        number: '91%',
        label: 'of diners say reviews decide where they eat',
        source: 'RightResponse AI Restaurant Diner Survey, 2024',
        context: 'Your rating is the doorway. Most diners decide whether to walk through it before they ever see your menu.',
      },
      {
        number: '71%',
        label: 'changed their mind and chose elsewhere after negative reviews',
        source: 'RightResponse AI Restaurant Diner Survey, 2024',
        context: 'A single unaddressed complaint does not just sit there. It actively sends your next booking to a competitor.',
      },
      {
        number: '63%',
        label: 'who left a negative review never heard back',
        source: 'ReviewTrackers Online Reviews Survey, 2021',
        context: 'Most owners never see the bad review. The diner who wrote it did, and so does everyone reading it after them.',
      },
    ],
    barChart1: {
      title: 'Where diners read reviews: Google leads every year',
      subtitle: 'Google’s share of consumers reading reviews, 2023–2025',
      data: [
        { year: '2023', value: 87 },
        { year: '2024', value: 81 },
        { year: '2025', value: 83 },
      ],
      source: 'BrightLocal Local Consumer Review Survey 2023, 2024, 2025',
      unit: '%',
    },
    barChart2: {
      title: 'Where diners check restaurant ratings',
      subtitle: 'Google is checked twice as often as the next platform',
      data: [
        { label: 'Google', value: 46 },
        { label: 'Yelp', value: 23 },
        { label: 'TripAdvisor', value: 9 },
        { label: 'OpenTable', value: 6 },
      ],
      source: 'Toast Restaurant Diner Survey, 2024',
      unit: '%',
      xKey: 'label',
    },
    donut: {
      title: 'Will an unhappy diner give you another chance?',
      subtitle: 'Whether a diner who left a negative review comes back',
      data: [
        { name: 'Returns if you respond and show you care', value: 66, color: '#22c55e' },
        { name: 'Lost if the review goes unanswered', value: 34, color: '#ef4444' },
      ],
      source: 'Toast Restaurant Feedback Survey, 2024',
    },
    responseExpectation: {
      title: '',
      data: [],
      source: '',
      unit: '%',
    },
    fixes: [
      {
        icon: 'Bell',
        headline: 'Catch the review while the table is still warm',
        body: 'Ominvo pings you the moment a Google review posts, not days later. You reply while the diner still remembers the meal and everyone reading can see you cared.',
      },
      {
        icon: 'MessageSquare',
        headline: 'Reply like an owner, not a chain',
        body: 'Four AI tones tuned to how real restaurateurs talk. Apologise properly for the cold plate, thank them for the kind word. No corporate filler, no placeholders.',
      },
      {
        icon: 'TrendingUp',
        headline: 'Every recovered star feeds the till',
        body: 'For independent restaurants, one star is worth 5–9% in revenue. Responding lifts your average over time, and a higher average puts you in front of diners who filtered you out.',
      },
    ],
    ctaHeadline: 'Your next empty table is being decided in a review right now.',
    ctaSubline: 'Built for restaurants — every Google review answered without lifting a finger. Meta, Trustpilot, and Yelp next.',
  },
  gyms: {
    slug: 'gyms',
    name: 'Gyms & Studios',
    heroHeadline: 'Your members Google you before they ever set foot inside.',
    heroSubline: 'In a high-churn industry, online reputation is your first impression — and your retention weapon.',
    heroStat: '92%',
    heroStatSource: 'of potential members check reviews before joining — Fitness industry research, 2025',
    statCards: [
      {
        number: '61%',
        label: 'of fitness reviews go unanswered',
        source: 'Reputation.com Fitness Industry Report, 2024',
        context: 'More than half of all gym reviews — positive and negative — never get acknowledged. Every unanswered one signals to the next prospect that nobody is home.',
      },
      {
        number: '63%',
        label: 'review volume growth in fitness year-over-year',
        source: 'Reputation.com Fitness Industry Report, 2024',
        context: 'The conversation about your gym is accelerating. More potential members are reading and writing reviews than ever — the window to respond keeps getting smaller.',
      },
      {
        number: '45%',
        label: 'more likely to visit a gym that responds to negative reviews',
        source: 'ReviewTrackers',
        context: 'Responding to criticism is not damage control — it actively drives new members through the door.',
      },
    ],
    barChart1: {
      title: 'Fitness Review Volume Growth (YoY)',
      subtitle: 'Annual review volume growth in the fitness sector — the conversation about your gym is accelerating.',
      data: [
        { year: '2022', value: 100 },
        { year: '2023', value: 146 },
        { year: '2024', value: 163 },
      ],
      source: 'Reputation.com Fitness Industry Report, 2024',
      unit: 'Index (2022 = 100)',
    },
    barChart2: {
      title: 'Where People Research Gyms Online',
      subtitle: 'Google dominates — but potential members cross-reference across platforms before committing.',
      data: [
        { label: 'Google', value: 63 },
        { label: 'Yelp', value: 26 },
        { label: 'Facebook', value: 21 },
        { label: 'ClassPass', value: 9 },
      ],
      source: 'ReviewTrackers Online Reviews Report',
      unit: '% of consumers',
      xKey: 'label',
    },
    donut: {
      title: 'Reviews Drive the Decision to Join',
      subtitle: 'The vast majority of potential members have already read your reviews before you ever speak to them.',
      data: [
        { name: 'Check reviews before joining', value: 92, color: '#F5B84B' },
        { name: 'Join without checking', value: 8, color: '#333333' },
      ],
      source: 'Fitness industry research, 2025',
    },
    responseExpectation: {
      title: '',
      data: [],
      source: '',
      unit: '%',
    },
    fixes: [
      {
        icon: 'Bell',
        headline: 'Catch the review before doubt sets in',
        body: 'A prospect reads a 2-star review about your locker rooms with no reply and moves on. Ominvo alerts you the moment it lands — draft a reply in seconds, post it before they choose the gym down the road.',
      },
      {
        icon: 'MessageSquare',
        headline: 'One dashboard for every review',
        body: 'Review volume in fitness grew 63% last year. You cannot track all of it manually. Ominvo puts every platform in one place — sorted, filtered, ready to respond. No tabs, no spreadsheets.',
      },
      {
        icon: 'TrendingUp',
        headline: 'Respond more, rank higher',
        body: 'Your response rate is sitting at 39%. Competitors responding to everything look more trustworthy — and rank above you. AI-drafted replies in your voice. One click to post. Response rate climbs. Members notice.',
      },
    ],
    ctaHeadline: 'Your next member is reading your reviews right now.',
    ctaSubline: 'Built for gyms — every Google review answered without lifting a finger. Meta, Trustpilot, and Yelp next.',
  },
  dental: {
    slug: 'dental',
    name: 'Dental Offices',
    heroHeadline: 'Your patients Google you before they ever book.',
    heroSubline: 'In dental care, online reviews are not optional. They are the appointment before the appointment — and most practices have no idea what theirs are saying.',
    heroStat: '83%',
    heroStatSource: 'of Americans use online reviews to evaluate a dentist — Dentaly.org Consumer Survey, 2023',
    statCards: [
      {
        number: '85%',
        label: 'specifically use Google reviews when choosing a dentist',
        source: 'Dentaly.org Consumer Survey, 2023',
        context: 'Google is not one option among many for dental patients. It is the option. Your Google profile is your front door.',
      },
      {
        number: '70%',
        label: 'filter out practices below 4 stars',
        source: 'ReviewTrackers, 2022',
        context: 'Seven out of ten potential patients never even read your reviews if your average drops below 4.0. They have already moved on.',
      },
      {
        number: '63%',
        label: 'of patients who left a review never heard back',
        source: 'ReviewTrackers, 2022',
        context: 'Every unanswered review tells the next patient reading it that no one is home. HIPAA does not require silence — it requires care.',
      },
    ],
    barChart1: {
      title: 'What patients check before booking a dentist',
      subtitle: 'The signals that matter most when a new patient is deciding',
      data: [
        { label: 'Google reviews', value: 85 },
        { label: 'Star rating', value: 74 },
        { label: 'Friend referral', value: 61 },
        { label: 'Practice website', value: 48 },
      ],
      xKey: 'label',
      unit: '%',
      source: 'Dentaly.org Consumer Survey, 2023',
    },
    barChart2: {
      title: 'How a bad review affects patient trust',
      subtitle: 'The impact of a single negative review on booking decisions',
      data: [
        { label: 'Avoid the practice', value: 94 },
        { label: 'Filter out below 4 stars', value: 70 },
        { label: 'Expect reply within a week', value: 53 },
        { label: 'More likely to book if owner replied', value: 45 },
      ],
      xKey: 'label',
      unit: '%',
      source: 'ReviewTrackers, 2022',
    },
    donut: {
      title: 'What patients do after an unanswered bad review',
      subtitle: 'The cost of silence — where unhappy dental patients go',
      data: [
        { name: 'Book a different practice', value: 50, color: '#ef4444' },
        { name: 'Never return', value: 30, color: '#f97316' },
        { name: 'Warn friends & family', value: 15, color: '#eab308' },
        { name: 'Update their review later', value: 5, color: '#22c55e' },
      ],
      source: 'ReviewTrackers Online Reviews Survey, 2022; BrightLocal LCRS, 2024',
    },
    responseExpectation: {
      title: '',
      data: [],
      source: '',
      unit: '%',
    },
    fixes: [
      {
        icon: 'Bell',
        headline: 'Catch the review before the next patient sees it',
        body: 'Ominvo alerts you the moment a Google review posts. Reply while the patient still remembers the visit — and before the next prospect reading it forms an opinion.',
      },
      {
        icon: 'MessageSquare',
        headline: 'HIPAA-aware replies in your voice',
        body: 'Four AI tones built for dental practices. Replies never confirm a patient relationship or reference treatment details. Professional, warm, compliant. One click to post.',
      },
      {
        icon: 'TrendingUp',
        headline: 'Stars become bookings',
        body: 'Practices that respond consistently see star averages climb. A higher average puts you above the 4-star filter — in front of the 70% of patients who would have ruled you out.',
      },
    ],
    ctaHeadline: 'Every unanswered review is a patient who chose someone else.',
    ctaSubline: 'Built for dental practices — every Google review answered without lifting a finger. Meta, Trustpilot, and Yelp next.',
  },
  'med-spas': {
    slug: 'med-spas',
    name: 'Med Spas',
    heroHeadline: 'Your next client checks your stars before they check your services.',
    heroSubline: 'Med spas are growing fast — and so is competition. The clinic with better reviews wins the booking, even when the treatments are identical.',
    heroStat: '66%',
    heroStatSource: "of med spa customers won't consider a clinic rated below 4.5 stars — Zenoti 2024 Medspa Consumer Survey (1,195 US respondents)",
    statCards: [
      {
        number: '9,520',
        label: 'US med spas in 2024 — up from 1,600 in 2010',
        source: 'Pinch Med Spa Industry Data, 2024',
        context: 'The industry has grown 6x in 14 years. Every new clinic in your zip code is one more Google result your prospects scroll past.',
      },
      {
        number: '65%',
        label: 'of med spa clients are repeat customers',
        source: 'Market Research Future, 2024',
        context: 'Your reputation does not just decide who books once. It decides who comes back monthly. One bad review breaks a year-long client relationship.',
      },
      {
        number: '60%',
        label: 'research treatments online before booking',
        source: 'National Laser Institute via Brenton Way, 2024',
        context: 'Before a prospect ever calls, they have already read your reviews, your replies, and your competitors. The decision happens on Google, not on the phone.',
      },
    ],
    barChart1: {
      title: 'What med spa customers expect',
      subtitle: 'The signals that drive booking decisions in medical aesthetics',
      data: [
        { label: '4.5+ star rating', value: 66 },
        { label: 'Research online first', value: 60 },
        { label: 'Read recent reviews', value: 58 },
        { label: 'Check before-after photos', value: 47 },
      ],
      xKey: 'label',
      unit: '%',
      source: 'Zenoti 2024 Medspa Consumer Survey; Brenton Way industry data, 2024',
    },
    barChart2: {
      title: 'How a bad review changes booking behavior',
      subtitle: 'The cost of one unanswered negative review in a high-trust industry',
      data: [
        { label: 'Avoid the clinic', value: 94 },
        { label: 'Filter out below 4 stars', value: 70 },
        { label: 'Expect reply within a week', value: 53 },
        { label: 'More likely to book if owner replied', value: 45 },
      ],
      xKey: 'label',
      unit: '%',
      source: 'ReviewTrackers Online Reviews Survey, 2022',
    },
    donut: {
      title: 'What customers do after an unanswered bad review',
      subtitle: 'The cost of silence — where unhappy med spa clients go',
      data: [
        { name: 'Book a different clinic', value: 50, color: '#ef4444' },
        { name: 'Never return', value: 30, color: '#f97316' },
        { name: 'Warn friends & family', value: 15, color: '#eab308' },
        { name: 'Update their review later', value: 5, color: '#22c55e' },
      ],
      source: 'ReviewTrackers Online Reviews Survey, 2022; BrightLocal LCRS, 2024',
    },
    responseExpectation: {
      title: '',
      data: [],
      source: '',
      unit: '%',
    },
    fixes: [
      {
        icon: 'Bell',
        headline: 'Reply before the next client sees the review',
        body: 'Ominvo alerts you the moment a Google review posts. Respond while the experience is fresh — and before the next prospect reading it forms an opinion about your clinic.',
      },
      {
        icon: 'MessageSquare',
        headline: 'Medically careful replies in your voice',
        body: 'Four AI tones built for the aesthetics industry. Replies never make medical claims, confirm a treatment relationship, or promise outcomes. Professional, warm, compliant. One click to post.',
      },
      {
        icon: 'TrendingUp',
        headline: 'Stars become recurring revenue',
        body: 'Med spas that respond consistently see star averages climb above the 4.5 threshold. That puts you in front of the 66% of prospects who would have ruled you out — and the 65% who become repeat clients.',
      },
    ],
    ctaHeadline: 'In medical aesthetics, your reviews are your reputation.',
    ctaSubline: 'Built for med spas — every Google review answered without lifting a finger. Meta, Trustpilot, and Yelp next.',
  },
  'auto-services': {
    slug: 'auto-services',
    name: 'Auto Services',
    heroHeadline: 'Your shop does honest work. Your reviews should say so.',
    heroSubline: 'Auto service customers choose on trust. One unanswered complaint drives them to the competitor across the street.',
    heroStat: '68%',
    heroStatSource: 'of customers rely on online reviews when selecting a repair shop (GuaranteedRemovals.com, 2024)',
    statCards: [
      {
        number: '174,200',
        label: 'Auto repair & maintenance centers in the US',
        source: 'Bureau of Labor Statistics, Q4 2023',
        context: 'More shops than ever competing for the same customers — your online reputation is what separates you from the one down the street.',
      },
      {
        number: '62%',
        label: 'of customers take their vehicle to the same provider for all services',
        source: 'AutoNetTV Consumer Survey via Aftermarket Matters',
        context: 'Loyalty is earned in the shop but lost online. A bad review that goes unanswered is enough to break the habit.',
      },
      {
        number: '81%',
        label: 'of consumers use Google to evaluate local businesses before visiting',
        source: 'Conceptual Minds, 2024',
        context: 'Your customers search before they show up. What they find before they arrive determines whether they arrive at all.',
      },
    ],
    barChart1: {
      title: 'Top reasons customers choose an auto shop',
      subtitle: 'Yodle Insights: What Consumers Want from Local Businesses',
      data: [
        { label: 'Quality of work', value: 39 },
        { label: 'Trustworthiness', value: 36 },
        { label: 'Reliability', value: 32 },
        { label: 'Online reviews', value: 22 },
        { label: 'Price', value: 18 },
      ],
      source: 'Yodle Insights: What Consumers Want from Local Businesses',
      unit: '%',
      xKey: 'label',
    },
    barChart2: {
      title: 'Where auto service customers leave reviews',
      subtitle: 'Platform breakdown for US auto repair shops',
      data: [
        { label: 'Google', value: 65 },
        { label: 'Yelp', value: 20 },
        { label: 'Facebook', value: 10 },
        { label: 'Other', value: 5 },
      ],
      source: '',
      unit: '%',
      xKey: 'label',
    },
    donut: {
      title: 'What auto customers mention most in reviews',
      subtitle: 'Top themes across Google reviews for auto repair shops',
      data: [
        { name: 'Honesty & trust', value: 38, color: '#F5B84B' },
        { name: 'Quality of work', value: 29, color: '#f97316' },
        { name: 'Wait time', value: 18, color: '#ef4444' },
        { name: 'Pricing transparency', value: 15, color: '#22c55e' },
      ],
      source: '',
    },
    responseExpectation: { title: '', data: [], source: '', unit: '%' },
    fixes: [
      {
        icon: 'Bell',
        headline: 'A customer claims you recommended repairs they did not need. No response for 10 days.',
        body: 'That is a serious concern and I want to address it directly. Every recommendation we make is based on what we find during the inspection — we document everything and I am happy to walk you through what we found and why we flagged it. Please call us or come in and ask for me personally. I would like to show you exactly what we were looking at.',
      },
      {
        icon: 'MessageSquare',
        headline: 'A five-star review: "Fast oil change, friendly staff." No reply posted.',
        body: 'Fast turnaround on an oil change is something we genuinely take pride in — glad the team made it easy. See you at the next one.',
      },
      {
        icon: 'TrendingUp',
        headline: 'A two-star review: "Quoted $200, paid $340 at pickup. No warning." Posted 3 weeks ago with no response.',
        body: 'That is not how we should be operating and I am sorry it happened that way. If the scope of work changes, we are supposed to call before we proceed — not surprise you at the register. I would like to understand exactly what happened on your visit. Please reach out directly so we can make this right.',
      },
    ],
    ctaHeadline: 'Trust is your best marketing. Protect it.',
    ctaSubline: 'Built for auto shops — every Google review answered without lifting a finger. Meta, Trustpilot, and Yelp next.',
  },
  'home-services': {
    slug: 'home-services',
    name: 'Home Services',
    heroHeadline: 'They called the other guy because his reviews answered back.',
    heroSubline: 'Plumbers, HVAC techs, electricians, and cleaners win the call when their Google profile looks alive. One unanswered complaint sends the next emergency job down the street.',
    heroStat: '87%',
    heroStatSource: 'of consumers read online reviews for local businesses including home service providers (BrightLocal Local Consumer Review Survey, 2024)',
    statCards: [
      {
        number: '87%',
        label: 'read online reviews before hiring a local pro',
        source: 'BrightLocal Local Consumer Review Survey, 2024',
        context: 'Your Google profile is the interview. Most homeowners decide whether to dial your number based on what they read before they ever call.',
      },
      {
        number: '94%',
        label: 'avoid a business after reading a negative review',
        source: 'ReviewTrackers Online Reviews Survey, 2022',
        context: 'A single unaddressed one-star review does not just sit there. It actively routes the next service call to a competitor in your zip code.',
      },
      {
        number: '53%',
        label: 'expect a reply to their review within one week',
        source: 'BrightLocal Local Consumer Review Survey, 2024',
        context: 'Most home service owners are on a job, not on Google. By the time they see the review, the customer who wrote it has already told three neighbors.',
      },
    ],
    barChart1: {
      title: 'How homeowners pick a service pro',
      subtitle: 'The signals that decide who gets the call for emergency and routine work',
      data: [
        { label: 'Google reviews', value: 81 },
        { label: 'Star rating', value: 73 },
        { label: 'Neighbor referral', value: 58 },
        { label: 'Website & photos', value: 42 },
      ],
      xKey: 'label',
      unit: '%',
      source: 'BrightLocal Local Consumer Review Survey, 2024; ReviewTrackers, 2022',
    },
    barChart2: {
      title: 'Where home service reviews live',
      subtitle: 'Platform breakdown for US plumbers, HVAC, electricians, and cleaners',
      data: [
        { label: 'Google', value: 73 },
        { label: 'Yelp', value: 14 },
        { label: 'Angi / HomeAdvisor', value: 9 },
        { label: 'Facebook', value: 4 },
      ],
      xKey: 'label',
      unit: '%',
      source: 'ReviewTrackers Online Reviews Report; industry estimates',
    },
    donut: {
      title: 'What homeowners do after an unanswered bad review',
      subtitle: 'The cost of silence — where the next service call goes instead',
      data: [
        { name: 'Call a different pro', value: 52, color: '#ef4444' },
        { name: 'Will not hire you again', value: 28, color: '#f97316' },
        { name: 'Warn neighbors & post on Nextdoor', value: 15, color: '#eab308' },
        { name: 'Update review if you respond', value: 5, color: '#22c55e' },
      ],
      source: 'ReviewTrackers Online Reviews Survey, 2022; BrightLocal LCRS, 2024',
    },
    responseExpectation: { title: '', data: [], source: '', unit: '%' },
    fixes: [
      {
        icon: 'Bell',
        headline: 'A one-star review: "Showed up two hours late, charged extra for the diagnostic." Sitting unanswered for 12 days.',
        body: 'That is not the experience we promise and I am sorry your day got blown up. Late arrivals should come with a call ahead and a price adjustment, not a surprise on the invoice. I would like to review the ticket personally and make this right. Please reach out directly and ask for me.',
      },
      {
        icon: 'MessageSquare',
        headline: 'A five-star review: "Fixed the AC in 30 minutes on a Sunday. Lifesaver." No response posted.',
        body: 'Sunday emergencies are exactly what the team trains for — glad we got the house cool again before the kids went to bed. Thanks for trusting us, and call anytime.',
      },
      {
        icon: 'TrendingUp',
        headline: 'A two-star review: "Quote was 40% under the final bill. Felt blindsided." Posted three weeks ago, no reply.',
        body: 'A 40 percent jump from quote to invoice is not how we operate and I want to understand exactly what happened on your job. Scope changes are supposed to be a phone call before the work, not a number on the bill after. Please reach out so I can pull the file and make it right.',
      },
    ],
    ctaHeadline: 'Every unanswered review is a service call someone else is taking.',
    ctaSubline: 'Built for home service pros — every Google review answered without lifting a finger. Meta, Trustpilot, and Yelp next.',
  },
}
