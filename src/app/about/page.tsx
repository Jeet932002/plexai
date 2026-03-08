export default function AboutPage() {
  return (
    <div className="bg-white">
      {/* Header */}
      <section className="bg-primary text-white py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h1 className="text-4xl md:text-5xl font-bold mb-6">About VIN PACK</h1>
          <div className="w-24 h-1 bg-secondary mx-auto"></div>
        </div>
      </section>

      {/* Our Story */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-16 items-center">
            <div>
              <h2 className="text-3xl font-bold text-primary mb-6">Leaders in Industrial Packaging</h2>
              <p className="text-gray-600 text-lg leading-relaxed mb-6">
                Established in the industrial hub of Ankleshwar, Gujarat, VIN PACK has grown to become a trusted name in the manufacturing and trading of PP/HDPE woven products.
              </p>
              <p className="text-gray-600 text-lg leading-relaxed mb-6">
                Our strategic location in the GIDC Industrial Estate allows us to efficiently serve clients across India with high-quality packaging solutions. We specialize in everything from raw materials like granules to finished products like specialized BOPP and FIBC bags.
              </p>
              <p className="text-gray-600 text-lg leading-relaxed">
                Led by Jeet Patel and Narendra Patel, our team is committed to innovation, quality, and building long-term relationships with our business partners.
              </p>
            </div>
            <div className="bg-gray-100 rounded-3xl p-12 relative overflow-hidden">
               <div className="absolute top-0 right-0 w-32 h-32 bg-secondary/10 rounded-full -mr-16 -mt-16"></div>
               <div className="relative z-10">
                 <h3 className="text-2xl font-bold text-primary mb-8 underline decoration-secondary decoration-4 underline-offset-8">Our Core Values</h3>
                 <ul className="space-y-6">
                   <li className="flex gap-4">
                     <span className="text-secondary text-2xl font-bold">01</span>
                     <div>
                       <h4 className="font-bold text-primary">Quality First</h4>
                       <p className="text-gray-500">We never compromise on the strength and durability of our products.</p>
                     </div>
                   </li>
                   <li className="flex gap-4">
                     <span className="text-secondary text-2xl font-bold">02</span>
                     <div>
                       <h4 className="font-bold text-primary">Customer Focus</h4>
                       <p className="text-gray-500">Tailoring our manufacturing to meet specific client needs.</p>
                     </div>
                   </li>
                   <li className="flex gap-4">
                     <span className="text-secondary text-2xl font-bold">03</span>
                     <div>
                       <h4 className="font-bold text-primary">Integrity</h4>
                       <p className="text-gray-500">Transparent trading and honest business practices.</p>
                     </div>
                   </li>
                 </ul>
               </div>
            </div>
          </div>
        </div>
      </section>

      {/* Team/Leadership */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold text-primary mb-12 text-center">Our Leadership</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-4xl mx-auto">
            <div className="bg-white p-8 rounded-2xl shadow-sm text-center">
              <div className="w-24 h-24 bg-primary rounded-full mx-auto mb-6 flex items-center justify-center text-white text-3xl font-bold">JP</div>
              <h3 className="text-xl font-bold text-primary">Jeet Patel</h3>
              <p className="text-secondary font-medium mb-4">Director</p>
              <p className="text-gray-500">+91 8140177662</p>
            </div>
            <div className="bg-white p-8 rounded-2xl shadow-sm text-center">
              <div className="w-24 h-24 bg-primary rounded-full mx-auto mb-6 flex items-center justify-center text-white text-3xl font-bold">NP</div>
              <h3 className="text-xl font-bold text-primary">Narendra Patel</h3>
              <p className="text-secondary font-medium mb-4">Director</p>
              <p className="text-gray-500">+91 9227177662</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
