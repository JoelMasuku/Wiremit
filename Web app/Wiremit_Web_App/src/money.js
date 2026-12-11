// Display amounts, fees, and totals as US dollars.
export const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
