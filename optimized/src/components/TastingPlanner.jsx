import React, { useState } from 'react';

const COFFEES = [
  { id: 'ethiopia', name: 'Yirgacheffe Washed', origin: 'Ethiopia', roast: 'Light', notes: 'Jasmine, bergamot, white peach', price: 6.5 },
  { id: 'colombia', name: 'Huila Pink Bourbon', origin: 'Colombia', roast: 'Light', notes: 'Blood orange, caramel, hibiscus', price: 7.0 },
  { id: 'guatemala', name: 'Antigua El Volcan', origin: 'Guatemala', roast: 'Medium', notes: 'Cocoa nib, toasted almond, plum', price: 6.0 },
  { id: 'kenya', name: 'Nyeri AA Peaberry', origin: 'Kenya', roast: 'Light', notes: 'Blackcurrant, grapefruit, cane sugar', price: 7.5 },
  { id: 'brazil', name: 'Cerrado Natural', origin: 'Brazil', roast: 'Medium', notes: 'Milk chocolate, hazelnut, fig', price: 5.5 },
  { id: 'sumatra', name: 'Gayo Wet-Hulled', origin: 'Indonesia', roast: 'Dark', notes: 'Cedar spice, dark cherry, molasses', price: 6.0 },
];

const ROAST_FILTERS = ['All', 'Light', 'Medium', 'Dark'];

export default function TastingPlanner() {
  const [filter, setFilter] = useState('All');
  const [selected, setSelected] = useState(['ethiopia', 'guatemala']);
  const [guests, setGuests] = useState(2);

  const visible = filter === 'All' ? COFFEES : COFFEES.filter((c) => c.roast === filter);

  const toggleCoffee = (id) => {
    setSelected((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : prev.length < 4 ? [...prev, id] : prev
    );
  };

  const flightCost = selected.reduce((sum, id) => {
    const coffee = COFFEES.find((c) => c.id === id);
    return sum + (coffee ? coffee.price : 0);
  }, 0);

  return (
    <section id="menu" className="section planner-section" aria-labelledby="menu-heading">
      <div className="container">
        <div className="section-head">
          <p className="eyebrow">Interactive Menu</p>
          <h2 id="menu-heading">Build a Seasonal Tasting Flight</h2>
          <p className="muted-copy">Pick up to four single-origin pours to estimate your table flight total.</p>
        </div>

        <div className="filter-row" role="group" aria-label="Filter coffees by roast level">
          {ROAST_FILTERS.map((roast) => (
            <button
              key={roast}
              type="button"
              className={`chip-btn ${filter === roast ? 'active' : ''}`}
              aria-pressed={filter === roast}
              onClick={() => setFilter(roast)}
            >
              {roast}
            </button>
          ))}
        </div>

        <div className="coffee-grid">
          {visible.map((coffee) => {
            const isPicked = selected.includes(coffee.id);
            return (
              <article key={coffee.id} className={`coffee-card ${isPicked ? 'picked' : ''}`}>
                <div className="coffee-top">
                  <h3>{coffee.name}</h3>
                  <span className="coffee-price">${coffee.price.toFixed(2)}</span>
                </div>
                <p className="coffee-meta">{coffee.origin} · {coffee.roast} roast</p>
                <p className="coffee-notes">{coffee.notes}</p>
                <button
                  type="button"
                  className="small-action-btn"
                  aria-pressed={isPicked}
                  onClick={() => toggleCoffee(coffee.id)}
                >
                  {isPicked ? `Remove ${coffee.name}` : `Add ${coffee.name}`}
                </button>
              </article>
            );
          })}
        </div>

        <div className="flight-summary" aria-live="polite">
          <div>
            <strong>{selected.length} pours selected</strong>
            <span className="muted-copy"> · Group size: {guests}</span>
          </div>
          <div className="summary-controls">
            <button
              type="button"
              className="small-action-btn stepper-btn"
              aria-label="Decrease group size"
              onClick={() => setGuests((g) => Math.max(1, g - 1))}
            >
              −
            </button>
            <button
              type="button"
              className="small-action-btn stepper-btn"
              aria-label="Increase group size"
              onClick={() => setGuests((g) => Math.min(8, g + 1))}
            >
              +
            </button>
            <span className="total-price">Estimated total: ${(flightCost * guests).toFixed(2)}</span>
          </div>
        </div>
      </div>
    </section>
  );
}
