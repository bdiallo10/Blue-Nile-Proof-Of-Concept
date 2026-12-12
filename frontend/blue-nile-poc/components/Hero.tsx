
import Image from "next/image";

export default function Hero() {
  return (
    <section className="relative min-h-[460px] md:min-h-[560px] flex items-center bg-[#f5f0e9]">
      <Image
        src="/images/Banner.png"
        alt="Elegant diamond jewelry"
        fill
        priority
        sizes="100vw"
        className="object-cover"
      />

      <div className="absolute inset-0 bg-black/35" />

      <div className="relative z-10 max-w-2xl px-8 md:px-20 text-white">
        <p className="uppercase tracking-[0.3em] text-sm mb-4">
          The Fine Jewelry Collection
        </p>

        <h1 className="font-serif text-4xl md:text-6xl leading-tight mb-6">
          Celebrate Every Brilliant Moment
        </h1>

        <p className="text-base md:text-lg mb-8">
          Discover exceptional diamonds and jewelry for
          life's most meaningful occasions.
        </p>

        <a
          href="#products"
          className="inline-block bg-white text-[#102c46] px-8 py-4 text-sm font-semibold hover:bg-gray-100 transition"
        >
          SHOP THE COLLECTION
        </a>
      </div>
    </section>
  );
}
