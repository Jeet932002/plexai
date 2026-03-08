import Link from 'next/link';
import Logo from './Logo';

const Navbar = () => {
  return (
    <nav className="bg-white border-b border-gray-100 sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-20">
          <div className="flex items-center">
            <Link href="/" className="flex items-center gap-2">
              <Logo className="w-10 h-10" />
              <div className="flex flex-col">
                <span className="text-xl font-bold text-primary tracking-wider leading-none">VIN PACK</span>
              </div>
            </Link>
          </div>
          <div className="hidden md:flex items-center space-x-8">
            <Link href="/" className="text-gray-700 hover:text-secondary font-medium transition-colors">Home</Link>
            <Link href="/products" className="text-gray-700 hover:text-secondary font-medium transition-colors">Products</Link>
            <Link href="/about" className="text-gray-700 hover:text-secondary font-medium transition-colors">About Us</Link>
            <Link href="/contact" className="bg-primary text-white px-6 py-2 rounded-md hover:bg-opacity-90 transition-all font-medium">Contact Us</Link>
          </div>

          {/* Mobile menu button (simplified for now) */}
          <div className="md:hidden flex items-center">
            <button className="text-primary focus:outline-none">
              <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M4 6h16M4 12h16m-7 6h7" />
              </svg>
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
