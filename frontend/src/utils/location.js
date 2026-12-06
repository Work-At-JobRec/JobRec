// Profile location helpers shared by Onboarding and the Edit Profile pop-up.
// A profile's location is stored as "City, ST" (e.g. "West Lafayette, IN").

export const US_STATES = [
  ["AL", "Alabama"], ["AK", "Alaska"], ["AZ", "Arizona"], ["AR", "Arkansas"],
  ["CA", "California"], ["CO", "Colorado"], ["CT", "Connecticut"], ["DE", "Delaware"],
  ["DC", "District of Columbia"], ["FL", "Florida"], ["GA", "Georgia"], ["HI", "Hawaii"],
  ["ID", "Idaho"], ["IL", "Illinois"], ["IN", "Indiana"], ["IA", "Iowa"],
  ["KS", "Kansas"], ["KY", "Kentucky"], ["LA", "Louisiana"], ["ME", "Maine"],
  ["MD", "Maryland"], ["MA", "Massachusetts"], ["MI", "Michigan"], ["MN", "Minnesota"],
  ["MS", "Mississippi"], ["MO", "Missouri"], ["MT", "Montana"], ["NE", "Nebraska"],
  ["NV", "Nevada"], ["NH", "New Hampshire"], ["NJ", "New Jersey"], ["NM", "New Mexico"],
  ["NY", "New York"], ["NC", "North Carolina"], ["ND", "North Dakota"], ["OH", "Ohio"],
  ["OK", "Oklahoma"], ["OR", "Oregon"], ["PA", "Pennsylvania"], ["RI", "Rhode Island"],
  ["SC", "South Carolina"], ["SD", "South Dakota"], ["TN", "Tennessee"], ["TX", "Texas"],
  ["UT", "Utah"], ["VT", "Vermont"], ["VA", "Virginia"], ["WA", "Washington"],
  ["WV", "West Virginia"], ["WI", "Wisconsin"], ["WY", "Wyoming"],
];

// "West Lafayette, IN" or "West Lafayette, Indiana" -> { city, state: "IN" }.
// Anything else stays whole in the city box so nothing the parser found is lost.
export function splitLocation(location) {
  const text = (location ?? "").trim();
  const comma = text.lastIndexOf(",");
  if (comma !== -1) {
    const tail = text.slice(comma + 1).trim().toLowerCase();
    const match = US_STATES.find(
      ([abbr, name]) => abbr.toLowerCase() === tail || name.toLowerCase() === tail
    );
    if (match) return { city: text.slice(0, comma).trim(), state: match[0] };
  }
  return { city: text, state: "" };
}

// ("West Lafayette", "IN") -> "West Lafayette, IN"; a missing part is left out.
export function joinLocation(city, state) {
  return [(city ?? "").trim(), state ?? ""].filter(Boolean).join(", ");
}

// Style for the State dropdowns: a small black chevron, used with Tailwind's appearance-none so the
// dropdown keeps the same rounded outline as the text boxes instead of the browser's grey default.
export const STATE_SELECT_STYLE = {
  backgroundImage:
    "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path d='M6 9l6 6 6-6' fill='none' stroke='black' stroke-width='2'/></svg>\")",
  backgroundRepeat: "no-repeat",
  backgroundSize: "14px",
  backgroundPosition: "right 10px center",
};
