import React, { useState } from "react";

const ImageWithFallback = ({
  src,
  alt = "Product Image",
  className = "",
  imgClassName = "",
  style = {},
  fallbackSrc,
}) => {
  const [error, setError] = useState(false);
  const [loaded, setLoaded] = useState(false);

  // High quality SVG placeholder with shopping bag pattern
  const defaultPlaceholder =
    "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600&auto=format&fit=crop&q=80";

  let effectiveSrc = src;
  if (typeof effectiveSrc === "string") {
    if (effectiveSrc.includes("media/http")) {
      const idx = effectiveSrc.indexOf("media/http");
      effectiveSrc = effectiveSrc.substring(idx + 6);
    }
    if (effectiveSrc.startsWith("http") && /%3F|%26|%3D/i.test(effectiveSrc)) {
      try {
        effectiveSrc = decodeURIComponent(effectiveSrc);
      } catch {
        // keep effectiveSrc as-is if malformed
      }
    }
  }

  const isContain = className.includes("object-contain") || imgClassName.includes("object-contain");
  const objectFitClass = isContain ? "object-contain" : "object-cover";
  const isRound = className.includes("rounded-full") || imgClassName.includes("rounded-full");
  const roundClass = isRound ? "rounded-full" : "";

  return (
    <div className={`relative overflow-hidden ${className}`} style={style}>
      {/* Shimmer placeholder while loading */}
      {!loaded && !error && (
        <div className="absolute inset-0 bg-slate-100/40 skeleton-shimmer z-0" />
      )}

      <img
        src={error ? (fallbackSrc || defaultPlaceholder) : (effectiveSrc || defaultPlaceholder)}
        alt={alt}
        loading="lazy"
        onLoad={() => setLoaded(true)}
        onError={() => {
          setError(true);
          setLoaded(true);
        }}
        className={`w-full h-full ${objectFitClass} ${roundClass} transition-opacity duration-300 ${
          loaded ? "opacity-100" : "opacity-0"
        } ${imgClassName}`}
      />
    </div>
  );
};

export default ImageWithFallback;
