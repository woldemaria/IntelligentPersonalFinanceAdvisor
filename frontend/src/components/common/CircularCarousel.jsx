import './CircularCarousel.css';

export default function CircularCarousel({
  items = [],
  preset = 'cylinder',
  intro = 'rise',
  cardWidth = 220,
  aspectRatio = 1,
  speed = 14,
  captions = false,
}) {
  if (!items.length) return null;

  const cardHeight = cardWidth / aspectRatio;
  const radius = Math.max(
    110,
    Math.round(cardWidth / (2 * Math.tan(Math.PI / items.length)))
  );

  return (
    <div
      className={`circular-carousel ${preset} ${intro === 'rise' ? 'intro-rise' : ''}`}
      style={{
        '--card-width': `${cardWidth}px`,
        '--card-height': `${cardHeight}px`,
        '--carousel-radius': `${radius}px`,
        '--carousel-speed': `${speed}s`,
      }}
      aria-label="Intelligent Personal Finance Advisor carousel"
    >
      <div className="circular-carousel-glow" />

      <div className="circular-carousel-stage">
        <div className="circular-carousel-cylinder">
          {items.map((item, index) => (
            <article
              className="circular-carousel-card"
              key={`${item.title}-${index}`}
              style={{
                '--card-angle': `${(360 / items.length) * index}deg`,
              }}
            >
              <img src={item.src} alt={item.alt} draggable="false" />

              {captions && (
                <div className="circular-carousel-caption">
                  <strong>{item.title}</strong>
                  <span>{item.subtitle}</span>
                </div>
              )}
            </article>
          ))}
        </div>
      </div>
    </div>
  );
}
