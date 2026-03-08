import Link from 'next/link';

export default function Home() {
  return (
    <div>
      {/* Hero Section */}
      <section className="relative bg-primary text-white py-24 overflow-hidden">
        <div className="absolute inset-0 opacity-10">
          <svg className="h-full w-full" viewBox="0 0 100 100" preserveAspectRatio="none">
            <path d="M0 100 L100 0 L100 100 Z" fill="currentColor" />
          </svg>
        </div>

        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10">
          <div className="md:w-2/3">
            <h1 className="text-4xl md:text-6xl font-extrabold mb-6 leading-tight">
              Premium Packaging <br />
              <span className="text-secondary">Solutions for Your Business</span>
            </h1>
            <p className="text-xl text-gray-300 mb-10 leading-relaxed">
              Manufacturer and trader of high-quality PP/HDPE woven bags, fabrics, and yarns. Delivering excellence from Ankleshwar, Gujarat to the world.
            </p>
            <div className="flex flex-wrap gap-4">
              <Link href="/products" className="bg-secondary text-primary px-8 py-3 rounded-md font-bold text-lg hover:bg-white transition-all">
                View Products
              </Link>
              <Link href="/contact" className="border-2 border-white text-white px-8 py-3 rounded-md font-bold text-lg hover:bg-white hover:text-primary transition-all">
                Get a Quote
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Expertise Section */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-primary mb-4">Our Expertise</h2>
            <div className="w-20 h-1 bg-secondary mx-auto"></div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-white p-8 rounded-xl shadow-sm hover:shadow-md transition-shadow border-t-4 border-secondary">
              <div className="w-14 h-14 bg-primary/10 rounded-lg flex items-center justify-center mb-6">
                <svg className="w-8 h-8 text-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
                </svg>
              </div>
              <h3 className="text-xl font-bold mb-4">Manufacturing</h3>
              <p className="text-gray-600">
                State-of-the-art production facility for PP/HDPE woven bags and fabrics with strict quality control.
              </p>
            </div>

            <div className="bg-white p-8 rounded-xl shadow-sm hover:shadow-md transition-shadow border-t-4 border-secondary">
              <div className="w-14 h-14 bg-primary/10 rounded-lg flex items-center justify-center mb-6">
                <svg className="w-8 h-8 text-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h3 className="text-xl font-bold mb-4">Quality Assurance</h3>
              <p className="text-gray-600">
                We use high-grade granules and advanced weaving technology to ensure durability and strength in every product.
              </p>
            </div>

            <div className="bg-white p-8 rounded-xl shadow-sm hover:shadow-md transition-shadow border-t-4 border-secondary">
              <div className="w-14 h-14 bg-primary/10 rounded-lg flex items-center justify-center mb-6">
                <svg className="w-8 h-8 text-primary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <h3 className="text-xl font-bold mb-4">Global Trade</h3>
              <p className="text-gray-600">
                Reliable supply chain and trading of PP/HDPE granules and specialized packaging materials.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Stats/Highlight Section */}
      <section className="py-16 bg-primary text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
            <div>
              <div className="text-4xl font-bold text-secondary mb-2">100%</div>
              <div className="text-sm uppercase tracking-widest text-gray-400">Quality Assured</div>
            </div>
            <div>
              <div className="text-4xl font-bold text-secondary mb-2">GIDC</div>
              <div className="text-sm uppercase tracking-widest text-gray-400">Strategic Location</div>
            </div>
            <div>
              <div className="text-4xl font-bold text-secondary mb-2">PP/HDPE</div>
              <div className="text-sm uppercase tracking-widest text-gray-400">Expertise</div>
            </div>
            <div>
              <div className="text-4xl font-bold text-secondary mb-2">Fast</div>
              <div className="text-sm uppercase tracking-widest text-gray-400">Delivery</div>
            </div>
          </div>
        </div>
      </section>

      {/* Call to Action */}
      <section className="py-20">
        <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl md:text-4xl font-bold mb-6">Ready to upgrade your packaging?</h2>
          <p className="text-lg text-gray-600 mb-10">
            Contact our team today for customized solutions and competitive pricing for your industrial packaging needs.
          </p>
          <Link href="/contact" className="bg-primary text-white px-10 py-4 rounded-md font-bold text-lg hover:bg-opacity-90 transition-all inline-block">
            Get in Touch
          </Link>
        </div>
      </section>
    </div>
  );
}
