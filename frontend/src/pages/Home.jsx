import { Link } from 'react-router-dom';
import {
  WalletCards,
  TrendingUp,
  BrainCircuit,
  ChartNoAxesCombined,
  PiggyBank,
  Target,
  ShieldCheck,
  ArrowRight,
  Sparkles,
  Menu,
  X,
  CreditCard,
  Activity,
  Lightbulb,
} from 'lucide-react';
import { useState } from 'react';
import CircularCarousel from '../components/common/CircularCarousel';
import './Home.css';

const features = [
  {
    icon: WalletCards,
    title: 'Personal Finance Dashboard',
    description:
      'View your income, expenses, balances, and financial activity in one organized dashboard.',
    color: 'blue',
  },
  {
    icon: ChartNoAxesCombined,
    title: 'Smart Budget Management',
    description:
      'Create budgets, monitor spending, and discover opportunities to improve your financial habits.',
    color: 'green',
  },
  {
    icon: BrainCircuit,
    title: 'AI Financial Assistant',
    description:
      'Ask financial questions and receive intelligent guidance through the integrated AI assistant.',
    color: 'purple',
  },
  {
    icon: PiggyBank,
    title: 'Savings Management',
    description:
      'Create savings goals, track your progress, and build better saving habits.',
    color: 'orange',
  },
  {
    icon: Activity,
    title: 'Financial Health Analysis',
    description:
      'Understand your financial health through financial indicators and personalized recommendations.',
    color: 'cyan',
  },
  {
    icon: Target,
    title: 'Spending Predictions',
    description:
      'Explore spending patterns and predictions to make more informed financial decisions.',
    color: 'pink',
  },
];

function BrandLogo({ compact = false }) {
  return (
    <Link
      to="/"
      className={`home-brand ${compact ? 'home-brand-compact' : ''}`}
      aria-label="Intelligent Personal Finance Advisor home"
    >
      <span className="home-brand-symbol" aria-hidden="true">
        <svg viewBox="0 0 64 64" focusable="false">
          <path
            d="M13 19.5 32 10l19 9.5v25L32 55 13 44.5v-25Z"
            fill="none"
            stroke="white"
            strokeWidth="2.6"
            strokeLinejoin="round"
          />
          <path
            d="M21 39V31.5l7-5 6 4 10-10"
            fill="none"
            stroke="#8ff3c4"
            strokeWidth="3.5"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M37.5 20.5H44v6.5"
            fill="none"
            stroke="#8ff3c4"
            strokeWidth="3"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <circle cx="21" cy="39" r="2.6" fill="white" />
          <circle cx="28" cy="26.5" r="2.3" fill="#8ff3c4" />
          <circle cx="44" cy="20.5" r="2.6" fill="white" />
          <path
            d="M25 47h14"
            stroke="white"
            strokeWidth="2.2"
            strokeLinecap="round"
            opacity=".8"
          />
        </svg>
      </span>

      <span className="home-brand-name">
        <strong>Intelligent Personal</strong>
        <strong>Finance Advisor</strong>
        <small>PLAN • BUDGET • SAVE • GROW</small>
      </span>
    </Link>
  );
}

function HeroIllustration() {
  return (
    <div className="hero-visual" aria-label="Financial analytics illustration">
      <div className="hero-glow" />

      <div className="hero-floating-card hero-floating-top">
        <span className="floating-icon green-icon">
          <TrendingUp size={19} />
        </span>
        <span>
          <small>Financial growth</small>
          <strong>Plan your future</strong>
        </span>
      </div>

      <div className="hero-dashboard">
        <div className="hero-dashboard-header">
          <div>
            <span className="hero-dashboard-label">FINANCIAL OVERVIEW</span>
            <h3>Smart Money Management</h3>
          </div>
          <span className="hero-dashboard-icon">
            <Sparkles size={19} />
          </span>
        </div>

        <div className="hero-demo-label">
          <span className="hero-demo-dot" />
          ILLUSTRATIVE DASHBOARD PREVIEW
        </div>

        <div className="hero-overview-grid">
          <div className="hero-overview-card hero-income-card">
            <span className="hero-overview-icon">
              <TrendingUp size={16} />
            </span>
            <small>Income overview</small>
            <strong>Manage income</strong>
            <span className="hero-overview-caption">Track money coming in</span>
          </div>

          <div className="hero-overview-card hero-expense-card">
            <span className="hero-overview-icon">
              <CreditCard size={16} />
            </span>
            <small>Expense overview</small>
            <strong>Monitor expenses</strong>
            <span className="hero-overview-caption">Understand spending</span>
          </div>
        </div>

        <div className="hero-analytics-card">
          <div className="hero-analytics-heading">
            <div>
              <strong>Spending activity</strong>
              <small>Visual spending overview</small>
            </div>
            <span><Activity size={17} /></span>
          </div>

          <div className="hero-chart">
            <div className="hero-chart-bars">
              <span style={{ height: '38%' }} />
              <span style={{ height: '58%' }} />
              <span style={{ height: '45%' }} />
              <span style={{ height: '76%' }} />
              <span style={{ height: '55%' }} />
              <span style={{ height: '88%' }} />
              <span style={{ height: '67%' }} />
              <span style={{ height: '96%' }} />
            </div>
            <div className="hero-chart-labels">
              <span>Mon</span>
              <span>Tue</span>
              <span>Wed</span>
              <span>Thu</span>
              <span>Fri</span>
              <span>Sat</span>
              <span>Sun</span>
            </div>
          </div>
        </div>

        <div className="hero-budget-card">
          <div className="hero-budget-heading">
            <span><Target size={16} /></span>
            <strong>Budget planning</strong>
            <small>Stay on track</small>
          </div>

          <div className="hero-budget-row">
            <div><span>Monthly budget</span><strong>Plan spending</strong></div>
            <div className="hero-budget-track">
              <span className="budget-progress-one" />
            </div>
          </div>

          <div className="hero-budget-row">
            <div><span>Savings goals</span><strong>Grow savings</strong></div>
            <div className="hero-budget-track">
              <span className="budget-progress-two" />
            </div>
          </div>
        </div>

        <div className="hero-ai-note">
          <span><BrainCircuit size={18} /></span>
          <div>
            <strong>AI Financial Assistant</strong>
            <small>Intelligent financial guidance</small>
          </div>
          <Sparkles size={17} />
        </div>
      </div>

      <div className="hero-floating-card hero-floating-bottom">
        <span className="floating-icon purple-icon">
          <BrainCircuit size={19} />
        </span>
        <span>
          <small>Intelligent assistance</small>
          <strong>Smarter decisions</strong>
        </span>
      </div>
    </div>
  );
}

const carouselItems = [
  {
    src: '/images/finance-advisor-hero.webp',
    alt: 'Intelligent Personal Finance Advisor dashboard',
    title: 'Financial Health',
    subtitle: 'Understand your financial position',
  },
  {
    src: '/images/finance-advisor-hero.webp',
    alt: 'Intelligent Personal Finance Advisor budget dashboard',
    title: 'Budget Planning',
    subtitle: 'Manage your income and expenses',
  },
  {
    src: '/images/finance-advisor-hero.webp',
    alt: 'Intelligent Personal Finance Advisor AI dashboard',
    title: 'AI Financial Advice',
    subtitle: 'Make smarter financial decisions',
  },
];

export default function Home() {
  const [menuOpen, setMenuOpen] = useState(false);

  const closeMenu = () => setMenuOpen(false);

  return (
    <main className="public-home">
      <header className="public-navbar">
        <div className="public-navbar-inner">
          <BrandLogo />

          <button
            type="button"
            className="mobile-menu-button"
            onClick={() => setMenuOpen(!menuOpen)}
            aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'}
            aria-expanded={menuOpen}
          >
            {menuOpen ? <X size={24} /> : <Menu size={24} />}
          </button>

          <nav className={`public-nav-links ${menuOpen ? 'nav-open' : ''}`}>
            <a href="#home" onClick={closeMenu}>Home</a>
            <a href="#features" onClick={closeMenu}>Features</a>
            <a href="#about" onClick={closeMenu}>About</a>
            <Link to="/login" className="nav-login" onClick={closeMenu}>
              Login
            </Link>
            <Link to="/register" className="nav-register" onClick={closeMenu}>
              Register <ArrowRight size={16} />
            </Link>
          </nav>
        </div>
      </header>

      <section className="home-hero" id="home">
        <div className="home-hero-inner">
          <div className="hero-content">
            <div className="hero-eyebrow">
              <Sparkles size={15} />
              INTELLIGENT FINANCIAL MANAGEMENT
            </div>

            <h1>
              Take control of your money.
              <span> Build a smarter financial future.</span>
            </h1>

            <p className="hero-description">
              Intelligent Personal Finance Advisor helps you manage your
              income, track expenses, optimize budgets, plan savings, and
              make informed financial decisions with AI-powered assistance.
            </p>

            <div className="hero-actions">
              <Link to="/register" className="hero-primary-button">
                Get Started <ArrowRight size={18} />
              </Link>

              <a href="#features" className="hero-secondary-button">
                Explore Features
              </a>
            </div>

            <div className="hero-trust-note">
              <ShieldCheck size={17} />
              Your financial management, organized in one place.
            </div>
          </div>

          <div style={{ width: '100%', height: '560px', position: 'relative' }}>
            <CircularCarousel
              items={carouselItems}
              preset="cylinder"
              intro="rise"
              cardWidth={220}
              aspectRatio={1}
              speed={14}
              captions
            />
          </div>
        </div>
      </section>

      <section className="home-benefits">
        <div className="home-benefit">
          <span><WalletCards size={21} /></span>
          <div>
            <strong>Manage</strong>
            <small>Organize your finances</small>
          </div>
        </div>

        <div className="home-benefit">
          <span><ChartNoAxesCombined size={21} /></span>
          <div>
            <strong>Analyze</strong>
            <small>Understand your spending</small>
          </div>
        </div>

        <div className="home-benefit">
          <span><BrainCircuit size={21} /></span>
          <div>
            <strong>Get Guidance</strong>
            <small>Use intelligent assistance</small>
          </div>
        </div>

        <div className="home-benefit">
          <span><TrendingUp size={21} /></span>
          <div>
            <strong>Grow</strong>
            <small>Work toward your goals</small>
          </div>
        </div>
      </section>

      <section className="home-features-section" id="features">
        <div className="home-section-heading">
          <span className="section-eyebrow">OUR SYSTEM FEATURES</span>
          <h2>Everything you need to manage your finances</h2>
          <p>
            A collection of intelligent tools designed to help you understand,
            organize, and improve your personal financial management.
          </p>
        </div>

        <div className="home-feature-grid">
          {features.map((feature) => {
            const Icon = feature.icon;

            return (
              <article className="home-feature-card" key={feature.title}>
                <div className={`feature-icon ${feature.color}`}>
                  <Icon size={27} strokeWidth={1.9} />
                </div>

                <h3>{feature.title}</h3>
                <p>{feature.description}</p>

                <a href="#about" className="feature-learn-more">
                  Learn more <ArrowRight size={15} />
                </a>
              </article>
            );
          })}
        </div>
      </section>

      <section className="home-about-section" id="about">
        <div className="about-visual">
          <div className="about-visual-main">
            <div className="about-visual-icon">
              <BrainCircuit size={45} />
            </div>
            <span>INTELLIGENT FINANCIAL TECHNOLOGY</span>
            <strong>Better financial decisions start with better insights.</strong>
            <div className="about-visual-lines">
              <i />
              <i />
              <i />
            </div>
          </div>

          <div className="about-floating-icon">
            <Lightbulb size={25} />
          </div>
        </div>

        <div className="about-content">
          <span className="section-eyebrow">ABOUT OUR SYSTEM</span>
          <h2>Financial management made more intelligent.</h2>
          <p>
            Intelligent Personal Finance Advisor is designed to bring
            important personal finance activities together in one system.
            It combines financial tracking, budget management, savings and
            debt management, financial analysis, predictions, and AI-powered
            assistance.
          </p>
          <p>
            Its goal is to help users understand their financial situation,
            recognize spending patterns, and make more informed decisions
            about their money.
          </p>

          <Link to="/register" className="about-button">
            Start Managing Your Finances <ArrowRight size={17} />
          </Link>
        </div>
      </section>

      <section className="home-cta">
        <div>
          <span>YOUR FINANCIAL JOURNEY STARTS HERE</span>
          <h2>Make your money work toward your goals.</h2>
          <p>
            Start organizing your finances with Intelligent Personal Finance
            Advisor.
          </p>
        </div>

        <Link to="/register" className="cta-button">
          Create Your Account <ArrowRight size={18} />
        </Link>
      </section>

      <footer className="public-footer">
        <BrandLogo compact />
        <p>Plan • Budget • Save • Grow</p>
        <span>© {new Date().getFullYear()} Intelligent Personal Finance Advisor.</span>
      </footer>
    </main>
  );
}
