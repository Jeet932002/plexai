const products = [
  {
    title: "PP / HDPE Woven Bags",
    description: "High-strength woven bags suitable for packing food grains, chemicals, fertilizers, and industrial goods.",
    icon: (
      <svg className="w-12 h-12 text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" />
      </svg>
    )
  },
  {
    title: "PP / HDPE Woven Fabric",
    description: "Versatile and durable fabric used for covering, sheltering, and manufacturing specialized packaging solutions.",
    icon: (
      <svg className="w-12 h-12 text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M4 5a1 1 0 011-1h14a1 1 0 011 1v14a1 1 0 01-1 1H5a1 1 0 01-1-1V5z" />
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M4 9h16m-16 6h16M9 4v16m6-16v16" />
      </svg>
    )
  },
  {
    title: "BOPP Bags",
    description: "Biaxially Oriented Polypropylene bags with excellent clarity and high tensile strength, ideal for retail packaging.",
    icon: (
      <svg className="w-12 h-12 text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
      </svg>
    )
  },
  {
    title: "FIBC Bags",
    description: "Flexible Intermediate Bulk Containers (Jumbo Bags) for transporting and storing large quantities of dry products.",
    icon: (
      <svg className="w-12 h-12 text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 012-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" />
      </svg>
    )
  },
  {
    title: "PP Belt & PP Yarn",
    description: "High-tenacity polypropylene belts and yarns for industrial sewing and heavy-duty strapping applications.",
    icon: (
      <svg className="w-12 h-12 text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M8 7h12m0 0l-4-4m4 4l-4 4m0 6H4m0 0l4 4m-4-4l4-4" />
      </svg>
    )
  },
  {
    title: "PP / HDPE Granules",
    description: "Trading high-quality recycled and virgin plastic granules for various manufacturing processes.",
    icon: (
      <svg className="w-12 h-12 text-secondary" fill="none" viewBox="0 0 24 24" stroke="currentColor">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
      </svg>
    )
  }
];

export default function ProductsPage() {
  return (
    <div className="bg-white">
      {/* Header */}
      <section className="bg-gray-50 py-16 border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h1 className="text-4xl font-bold text-primary mb-4">Our Products</h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Comprehensive industrial packaging solutions manufactured with precision and high-grade materials.
          </p>
        </div>
      </section>

      {/* Product Grid */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-12">
            {products.map((product, index) => (
              <div key={index} className="group border border-gray-100 rounded-2xl p-8 hover:bg-primary transition-all duration-300 hover:shadow-xl flex flex-col items-center text-center">
                <div className="mb-6 group-hover:scale-110 transition-transform duration-300">
                  {product.icon}
                </div>
                <h3 className="text-2xl font-bold text-primary mb-4 group-hover:text-white transition-colors">
                  {product.title}
                </h3>
                <p className="text-gray-600 group-hover:text-gray-300 transition-colors leading-relaxed">
                  {product.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Quality Commitment */}
      <section className="py-16 bg-primary text-white overflow-hidden relative">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative z-10 text-center">
          <h2 className="text-3xl font-bold mb-8">Quality You Can Trust</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="border border-white/20 p-6 rounded-lg">
              <h4 className="font-bold text-secondary mb-2 uppercase tracking-wide">High Durability</h4>
              <p className="text-sm text-gray-300">Our bags and fabrics are designed to withstand extreme conditions and heavy loads.</p>
            </div>
            <div className="border border-white/20 p-6 rounded-lg">
              <h4 className="font-bold text-secondary mb-2 uppercase tracking-wide">Advanced Tech</h4>
              <p className="text-sm text-gray-300">Utilizing modern weaving machines for consistent pattern and strength.</p>
            </div>
            <div className="border border-white/20 p-6 rounded-lg">
              <h4 className="font-bold text-secondary mb-2 uppercase tracking-wide">Custom Sizes</h4>
              <p className="text-sm text-gray-300">We provide tailored packaging solutions based on your specific requirements.</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
