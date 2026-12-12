import Chatbot from "@/components/Chatbot";
import Hero from "@/components/Hero";
import Navbar from "@/components/Navbar";
import ProductCategories from "@/components/ProductCategories";
import ProductGrid from "@/components/ProductGrid";

export default function Home() {
  return (
    <main>
      <Navbar />
      <Hero />
      <ProductCategories />
      <ProductGrid />
      <Chatbot />
    </main>
  );
}