// Shared conversational NLU for Frontend Demo Mode & Clarification/Small-Talk parity.

const GREETING_ONLY_RE = /^(?:hi+|hello+|hey+|heyy+|namaste|namaskar|hola|yo|howdy|greetings|good\s*(?:morning|afternoon|evening|day)|sup|wassup|what'?s\s*up)(?:\s+(?:there|bot|assistant|cjn|friend|bro|dude|sir|ma'?am|team))?[!.,?~\s]*$/i;
const WELLBEING_RE = /^(?:(?:hi+|hello+|hey+)\s*[,!.\s]*)?(?:how\s+(?:are|r)\s+(?:you|u)(?:\s+doing|\s+today)?|how'?s\s+it\s+going|how\s+do\s+you\s+do|kaise\s+ho|kya\s+haal(?:\s+hai)?|all\s+good|you\s+good\??)[!.,?\s]*$/i;
const THANKS_RE = /^(?:thanks?(?:\s+(?:a\s+lot|so\s+much|you))?|thank\s+you(?:\s+(?:so\s+much|very\s+much))?|ty|thx|tysm|appreciated|much\s+appreciated|dhanyawad|shukriya)[!.,?\s]*$/i;
const COMPLIMENT_RE = /^(?:(?:that'?s|this\s+is|you'?re|it'?s)\s+)?(?:(?:very|so|really|super|quite)\s+)?(?:awesome|great|cool|nice|helpful|amazing|good\s+job|well\s+done|smart|brilliant|love\s+(?:this|it))(?:\s+(?:thanks?|thank\s+you))?[!.,?\s]*$/i;
const FAREWELL_RE = /^(?:bye+|good\s*bye|see\s+you(?:\s+soon|\s+later)?|take\s+care|good\s*night|cya|ttyl)[!.,?\s]*$/i;
const ACK_RE = /^(?:ok(?:ay)?|got\s+it|alright|sure|fine|sounds\s+good|cool|nice|hmm+|uh+h|aha|noted)[!.,?\s]*$/i;
const LEADING_GREETING_RE = /^(?:(?:hi+|hello+|hey+|heyy+|namaste|good\s*(?:morning|afternoon|evening)|hola)(?:\s+(?:there|bot|assistant|cjn))?\s*[,!.\-:]*\s*)+/i;

const OUT_OF_SCOPE_PATTERNS = [
  /\b(weather|temperature|rain|climate|forecast|humidity|sunny|cloudy)\b/i,
  /\b(president|prime\s*minister|election|politics|government|parliament|senate)\b/i,
  /\b(recipe|cook|cooking|food|bake|ingredients|biryani|pizza|pasta|coffee|tea)\b/i,
  /\b(write\s*(a\s*)?(python|javascript|c\+\+|java|html|css)?\s*(code|script|game|program|bot)|fibonacci|palindrome|sort\s*array)\b/i,
  /\b(capital\s*of|distance\s*to|population\s*of|who\s*won\s*the\s*(world\s*cup|match|ipl)|cricket\s*score|football\s*match)\b/i,
  /\b(movie|song|lyrics|netflix|celebrity|actor|actress|horoscope|astrology|joke|tell\s*me\s*a\s*joke)\b/i,
  /\b(bitcoin|crypto|stock\s*price|share\s*market|forex)\b/i,
  /\b(medicine|symptom|fever|headache|doctor|diagnosis|legal\s*advice|divorce)\b/i,
];

const DOMAIN_SIGNAL_RE = /\b(cjn|continuous\s*job\s*network|jnn|job|jobs|intern|internship|internships|career|placement|placements|resume|cv|interview|aptitude|coding|skill|skills|mentor|mentoring|alumni|college|campus|tpo|employer|recruiter|company|hiring|hire|vacancy|vacancies|salary|offer|student|fresher|graduate|register|signup|sign\s*up|login|account|portal|role|free|coursera|naukri|linkedin|indeed|internshala|video\s*resume|talent\s*parade|shark\s*tank|offer\s*room|salary\s*ladder|project\s*showcase|resume\s*lab|browse\s*jobs|my\s*drives)\b/i;

const ROLE_ID_RE = /\b(which\s+role\s+(?:suits|fits|is\s+(?:right|best|good)\s+for)\s+me|should\s+i\s+(?:register|join|sign\s*up|login|log\s*in)\s+as|(?:what|which)\s+(?:role|account|portal)\s+(?:should\s+i|do\s+i)\s+(?:choose|pick|select|use|register)|am\s+i\s+(?:a\s+)?(?:candidate|student|mentor|employer)|(?:student|candidate|mentor|employer|recruiter|college|tpo)\s*(?:,|\/|or|vs)\s*(?:student|candidate|mentor|employer|recruiter|college|tpo))\b/i;

const COMPARISON_RE = /\b(coursera|udemy|edx|upgrad|naukri|linkedin|indeed|internshala|glassdoor|monster|shine|youtube|google\s*meet|zoom|different\s+from|better\s+than|compare[ds]?\s+(?:to|with)|vs\.?|versus|why\s+(?:should\s+.*?|use|choose|join)\s*cjn|what\s+makes\s+cjn\s+different|already\s+(?:use|have)\s*(?:linkedin|naukri))\b/i;

const HOW_TO_JOIN_RE = /\b(how\s*(?:do\s*i\s*|can\s*i\s*|to\s*)?(?:join|register|signup|sign\s*up|enroll|apply)|create\s*(an?\s*)?account|candidate\s*login|student\s*registration|college\s*onboarding)\b/i;

export function expandShorthand(text) {
  return text
    .replace(/\bcgn\b/gi, 'cjn')
    .replace(/\bty\b/gi, 'third year')
    .replace(/\bsy\b/gi, 'second year')
    .replace(/\bfy\b/gi, 'first year')
    .replace(/\bclg\b/gi, 'college')
    .replace(/\bplz\b|\bpls\b/gi, 'please')
    .replace(/\bu\b/gi, 'you')
    .replace(/\br\b/gi, 'are')
    .replace(/\bhw\b/gi, 'how')
    .replace(/\bwat\b|\bwht\b/gi, 'what')
    .replace(/\babt\b/gi, 'about')
    .replace(/\bdiff\b/gi, 'different')
    .replace(/\s+/g, ' ')
    .trim();
}

function detectSmallTalk(text) {
  const clean = text.trim();
  if (GREETING_ONLY_RE.test(clean)) return 'greeting';
  if (WELLBEING_RE.test(clean)) return 'wellbeing';
  if (THANKS_RE.test(clean)) return 'thanks';
  if (COMPLIMENT_RE.test(clean)) return 'compliment';
  if (FAREWELL_RE.test(clean)) return 'farewell';
  if (ACK_RE.test(clean)) return 'ack';
  return null;
}

function extractUserProfile(history, currentText) {
  const allUserText = [...history.filter(m => m.sender === 'user').map(m => m.content), currentText]
    .map(expandShorthand)
    .join(' ');
  const low = allUserText.toLowerCase();
  const isHiring = /\b(we\s+are\s+hiring|want\s+to\s+hire|post\s+(?:a\s+)?(?:job|internship|vacancy)|i\s+am\s+(?:an?\s+)?(?:employer|recruiter|hr\b))\b/.test(low);
  const isStudent = /\b(student|fresher|b\.?tech|b\.?e\.?|bca|mca|mba|third\s*year|second\s*year|first\s*year|final\s*year|graduate)\b/.test(low);
  const yearMatch = low.match(/\b(first|1st|second|2nd|third|3rd|fourth|4th|final)[\s-]*year\b/);
  const branchMatch = low.match(/\b(cse|computer\s*science|it|ece|eee|mechanical|mech|civil|ai\s*&?\s*ds|data\s*science)\b/);
  const workMatch = allUserText.match(/\b(?:working|interning|intern|placed)\s+(?:at|in|with)\s+([a-z0-9][a-z0-9 &.-]{1,30})/i);
  let company = null;
  if (workMatch) {
    company = workMatch[1].split(/\b(?:which|what|how|should|and|or)\b/i)[0].replace(/[.,?!]+$/, '').trim();
  }
  return {
    role: isStudent && !isHiring ? 'student' : isHiring ? 'employer' : null,
    isHiring,
    year: yearMatch ? yearMatch[0] : null,
    branch: branchMatch ? branchMatch[0].toUpperCase() : null,
    company: company || null,
  };
}

export function understandQuery(rawText, lang = 'en', history = []) {
  const raw = rawText.trim();
  if (!raw) return null;

  const pureKind = detectSmallTalk(raw);
  if (pureKind) {
    const replies = {
      greeting: 'Hi! 👋',
      wellbeing: "I'm doing well, thanks for asking! How are you?",
      thanks: "You're welcome! Let me know if you need anything else.",
      compliment: "Thank you! Glad I could help. Let me know if you have any more questions.",
      farewell: 'Goodbye! Best of luck with your goals.',
      ack: 'Got it! Feel free to ask whenever you have a question.',
    };
    return {
      sender: 'assistant',
      lang,
      content: replies[pureKind] || 'Hi! 👋',
      sources: [],
      cta: null,
      follow_up_chips: [],
    };
  }

  const hasLeadingGreeting = LEADING_GREETING_RE.test(raw);
  const stripped = hasLeadingGreeting ? raw.replace(LEADING_GREETING_RE, '').trim() : raw;
  const expanded = expandShorthand(stripped);
  const low = expanded.toLowerCase();

  if (hasLeadingGreeting) {
    const afterKind = detectSmallTalk(stripped);
    if (!stripped || afterKind) {
      return understandQuery(stripped || 'hi', lang, history);
    }
  }

  const greetingPrefix = hasLeadingGreeting ? 'Hi! 👋 ' : '';
  const hasDomain = DOMAIN_SIGNAL_RE.test(low);

  if (!hasDomain && OUT_OF_SCOPE_PATTERNS.some(re => re.test(low))) {
    return {
      sender: 'assistant',
      lang,
      content: "I'm designed to help with CJN (Continuous Job Network) and career, placement, or hiring questions, so I can't help with that topic. Feel free to ask if you have questions about jobs, internships, interview preparation, or CJN features.",
      sources: [],
      cta: null,
      follow_up_chips: [],
    };
  }

  const profile = extractUserProfile(history, raw);

  if (ROLE_ID_RE.test(low)) {
    const isWorking = Boolean(profile.company || /\b(working|interning|internship|employed|software engineer|developer|analyst)\b/.test(low));
    const bits = [profile.year, profile.branch, profile.role === 'student' ? 'student' : null, profile.company ? `currently working/interning at ${profile.company}` : null].filter(Boolean);
    const desc = bits.length ? bits.join(' ') : 'your background';
    let recLine;
    let whyLine;
    if (profile.isHiring && profile.role !== 'student') {
      recLine = 'Based on your goal to recruit candidates, the Employer role is the right fit.';
      whyLine = '- Employer access is built for companies posting vacancies, running assessments, and evaluating applicants.';
    } else if (profile.role === 'student' && isWorking) {
      recLine = `Based on ${desc}, you can actually fit two roles depending on your goal: Candidate (Student) as your primary account, and Mentor if you want to guide peers.`;
      whyLine = `- Use Candidate (Student) for your own career growth, project showcasing, interview practice, and future applications.\n- Because you already have industry experience${profile.company ? ` at ${profile.company}` : ''}, you can also contribute as a Mentor through Find a Mentor to share interview and workplace insights with other students.\n- Employer is not the right fit here—it is strictly for organizations recruiting and posting job vacancies.`;
    } else {
      recLine = `Based on ${desc}, you should register as a Candidate (Student).`;
      whyLine = '- Candidate (Student) gives you access to Project Showcase, Practice, AI Interview, Browse Jobs, and AI Video Resume (for personal practice).\n- Once you gain work experience or graduate, you can also guide other students as a Mentor; Employer is strictly for companies hiring talent.';
    }
    let content = `${greetingPrefix}${recLine}\nHow each role on CJN works:\n- Candidate (Student): For students and job seekers (including working students) showcasing projects, practicing with AI Video Resume (for personal study), practicing aptitude/coding, and applying for internships or full-time roles.\n- Mentor / Alumni: For students with industry experience, graduates, and professionals who want to guide students through Find a Mentor and share feedback.\n- Employer: Strictly for companies and recruiters posting vacancies, running assessments, and hiring candidates.\nWhy this fits:\n${whyLine}`;
    if (HOW_TO_JOIN_RE.test(low)) {
      content += '\nHow to register:\n- Open cjnnow.com, select Join as a candidate, and complete your profile and academic/skill details.';
    }
    return {
      sender: 'assistant',
      lang,
      audience: profile.isHiring && profile.role !== 'student' ? 'employer' : 'candidate',
      content,
      sources: ['https://cjnnow.com/'],
      cta: { url: 'https://cjnnow.com/candidate-login', label: 'Join as a candidate' },
      follow_up_chips: ['How do I register as a candidate?', 'How can CJN help me prepare for jobs?', 'What is Find a Mentor?'],
    };
  }

  if (COMPARISON_RE.test(low)) {
    const hasCourse = /\b(coursera|udemy|edx|upgrad|course)\b/.test(low);
    const hasBoard = /\b(naukri|linkedin|indeed|internshala|glassdoor|job\s*portal|job\s*board)\b/.test(low);
    const hook = hasCourse && hasBoard
      ? 'CJN combines live video job shows, skill practice, and direct hiring steps in one place—unlike standalone course platforms or text-only job portals.'
      : hasCourse
      ? 'Unlike pure course platforms that focus mainly on recorded classes, CJN is a 24/7 video career network connecting practice directly to hiring.'
      : 'Unlike traditional text-only job portals, CJN runs as a 24/7 video channel where candidates, colleges, and employers connect through live shows.';
    let content = `${greetingPrefix}${hook}\nHow CJN is different:\n- 24/7 Video Job Shows: Employers present roles and expectations in video shows, and candidates pitch their skills via Talent Parade and Project Showcase (while using AI Video Resume for personal practice).\n- Instant QR Actions: Each show links directly via QR code to assessments, interviews, or applications.\n- Practice + Feedback Together: Includes coding and aptitude Practice, Resume Lab, AI Interview practice, and Find a Mentor guidance from alumni.\nWhat this means for you:\n- Instead of only collecting certificates or uploading static PDFs, you can demonstrate real skills and connect with employers and colleges in one workflow.`;
    if (HOW_TO_JOIN_RE.test(low)) {
      content += '\nHow to get started:\n- Visit cjnnow.com, choose Join as a candidate, and complete your profile.';
    }
    return {
      sender: 'assistant',
      lang,
      audience: 'candidate',
      content,
      sources: ['https://cjnnow.com/'],
      cta: { url: 'https://cjnnow.com/candidate-login', label: 'Join as a candidate' },
      follow_up_chips: ['What is CJN?', 'How can CJN help me prepare for jobs?', 'How do I register as a candidate?'],
    };
  }

  const words = low.match(/[a-z0-9]+/g) || [];
  const isFollowup = history.length > 1 && words.length <= 7 && (/\b(it|they|this|that|them|these|more|else|free|employer|college)\b/.test(low) || /^(what|how) about\b|^and\b/.test(low));
  if (!hasDomain && !isFollowup && words.length <= 3) {
    return {
      sender: 'assistant',
      lang,
      content: `${greetingPrefix}Could you share a little more detail about what you're looking for? For example, are you asking about CJN features, which role fits you (student, college, or employer), or career and interview preparation?`,
      sources: [],
      cta: null,
      follow_up_chips: [],
    };
  }

  return null;
}
