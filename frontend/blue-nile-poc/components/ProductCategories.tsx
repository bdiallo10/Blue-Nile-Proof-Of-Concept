
import Image from "next/image";

const categories = [
  {
    id: 1,
    name: "Jewelry Collection 1",
    image: "/images/ring1.png",
  },
  {
    id: 2,
    name: "Jewelry Collection 2",
    image: "/images/ring2.png",
  },
  {
    id: 3,
    name: "Jewelry Collection 3",
    image: "/images/ring3.png",
  },
];

export default function ProductCategories() {
  return (
    <section id="categories" className="py-20 px-6 md:px-12">
      <div className="text-center mb-12">
        <h2 className="font-serif text-4xl text-[#102c46]">
          Shop by Category
        </h2>
        <p className="text-gray-600 mt-3">
          Discover our jewelry collections.
        </p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-8 max-w-6xl mx-auto">
        {categories.map((category) => (
          <div key={category.id} className="text-center group">
            <div className="relative aspect-square overflow-hidden bg-gray-100">
              <Image
                src={category.image}
                alt={category.name}
                fill
                sizes="(max-width: 640px) 100vw, 33vw"
                className="object-cover group-hover:scale-105 transition-transform duration-300"
              />
            </div>

            <h3 className="mt-5 text-xl font-medium text-[#102c46]">
              {category.name}
            </h3>
          </div>
        ))}
      </div>
    </section>
  );
}
