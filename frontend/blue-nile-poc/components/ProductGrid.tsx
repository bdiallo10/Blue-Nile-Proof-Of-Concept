
import ProductCard, { type Product } from "./ProductCard";

const products: Product[] = [
  {
    id: 1,
    name: "Jewelry Product 1",
    price: 1499,
    image: "/images/ring1.png",
    category: "Fine Jewelry",
  },
  {
    id: 2,
    name: "Jewelry Product 2",
    price: 999,
    image: "/images/ring2.png",
    category: "Fine Jewelry",
  },
  {
    id: 3,
    name: "Jewelry Product 3",
    price: 1299,
    image: "/images/ring3.png",
    category: "Fine Jewelry",
  },
];

export default function ProductGrid() {
  return (
    <section id="products" className="bg-[#faf9f7] py-20 px-6 md:px-12">
      <div className="max-w-7xl mx-auto">
        <div className="text-center mb-12">
          <h2 className="font-serif text-4xl text-[#102c46]">
            Featured Jewelry
          </h2>
          <p className="text-gray-600 mt-3">
            Explore our featured jewelry collection.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
          {products.map((product) => (
            <ProductCard
              key={product.id}
              product={product}
            />
          ))}
        </div>
      </div>
    </section>
  );
}
