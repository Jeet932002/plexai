import Link from 'next/link';
import Logo from './Logo';

const Footer = () => {
  return (
    <footer className="bg-primary text-white pt-16 pb-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-12 mb-12">
          {/* Brand and About */}
          <div>
            <div className="flex items-center gap-2 mb-6">
              <Logo className="w-10 h-10 filter brightness-0 invert" />
              <span className="text-2xl font-bold tracking-wider">VIN PACK</span>
            </div>
            <p className="text-gray-300 leading-relaxed mb-6">
              Leading manufacturer and trader of high-quality PP/HDPE woven bags, fabrics, and granules. Committed to excellence in packaging solutions.
            </p>
          </div>

          {/* Quick Links */}
          <div>
            <h3 className="text-xl font-bold mb-6 border-b border-secondary/30 pb-2">Quick Links</h3>
            <ul className="space-y-4">
              <li><Link href="/" className="text-gray-300 hover:text-secondary transition-colors">Home</Link></li>
              <li><Link href="/products" className="text-gray-300 hover:text-secondary transition-colors">Our Products</Link></li>
              <li><Link href="/about" className="text-gray-300 hover:text-secondary transition-colors">About Us</Link></li>
              <li><Link href="/contact" className="text-gray-300 hover:text-secondary transition-colors">Contact Us</Link></li>
            </ul>
          </div>

          {/* Contact Info */}
          <div>
            <h3 className="text-xl font-bold mb-6 border-b border-secondary/30 pb-2">Contact Us</h3>
            <ul className="space-y-4">
              <li className="flex items-start gap-3">
                <svg className="w-6 h-6 text-secondary shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
                </svg>
                <span className="text-gray-300">
                  Plot No.: 1706/4 GIDC Ind Estate,<br />
                  GIDC, Ankleshwar, Dist. Bharuch,<br />
                  Gujarat - 393002.
                </span>
              </li>
              <li className="flex items-center gap-3">
                <svg className="w-6 h-6 text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                </svg>
                <a href="mailto:vinpack.bag@gmail.com" className="text-gray-300 hover:text-secondary transition-colors">vinpack.bag@gmail.com</a>
              </li>
              <li className="flex items-center gap-3">
                <svg className="w-6 h-6 text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M3 5a2 2 0 012-2h3.28a1 1 0 01.948.684l1.498 4.493a1 1 0 01-.502 1.21l-2.257 1.13a11.042 11.042 0 005.516 5.516l1.13-2.257a1 1 0 011.21-.502l4.493 1.498a1 1 0 01.684.949V19a2 2 0 01-2 2h-1C9.716 21 3 14.284 3 6V5z" />
                </svg>
                <div className="text-gray-300">
                  <p>+91 8140177662 (Jeet Patel)</p>
                  <p>+91 9227177662 (Narendra Patel)</p>
                </div>
              </li>
            </ul>
          </div>
        </div>

        <div className="border-t border-gray-700 pt-8 text-center text-gray-400 text-sm">
          <p>&copy; {new Date().getFullYear()} VIN PACK. All rights reserved.</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
