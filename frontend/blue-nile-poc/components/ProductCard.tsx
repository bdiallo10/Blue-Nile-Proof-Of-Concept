
import Image from "next/image";

export type Product = {
  id: number;
  name: string;
  price: number;
  image: string;
  category: string;
};

type ProductCardProps = {
  product: Product;
};

export default function ProductCard({
  product,
}: ProductCardProps) {
  return (
    <div className="bg-white border border-gray-200 rounded-lg overflow-hidden shadow-sm hover:shadow-lg transition-shadow duration-300">

      {/* Product Image */}
      <div className="relative w-full h-72 bg-gray-100">
        <Image
          src={product.image}
          alt={product.name}
          fill
          sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
          className="object-cover hover:scale-105 transition-transform duration-300"
        />
      </div>

      {/* Product Information */}
      <div className="p-5">

        {/* Category */}
        <p className="text-sm text-gray-500 uppercase tracking-wide">
          {product.category}
        </p>

        {/* Product Name */}
        <h3 className="text-lg font-semibold text-[#102c46] mt-2">
          {product.name}
        </h3>

        {/* Product Price */}
        <p className="text-xl font-bold text-[#102c46] mt-3">
          {product.price.toLocaleString("en-US", {
            style: "currency",
            currency: "USD",
          })}
        </p>

        {/* Shopping Button - Demo Only */}
        <button
          type="button"
          disabled
          className="w-full mt-5 bg-[#102c46] text-white py-3 rounded-md opacity-60 cursor-not-allowed"
        >
          Add to Cart (Coming Soon)
        </button>

      </div>
    </div>
  );
}
