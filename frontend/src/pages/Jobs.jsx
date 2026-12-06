import { useEffect, useRef, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import LocationBar from "../components/LocationBar.jsx";
import JobCard from "../components/JobCard.jsx";
import JobListLinks from "../components/JobListLinks.jsx";
import { ChevronDownIcon, FunnelIcon, SearchIcon } from "../components/Icons.jsx";
import { fetchJobs } from "../api/jobs.js";
import EmptyJobsState from "../components/EmptyJobsState.jsx";
import { EMPTY_FILTERS, POSITION_TYPES, filterJobs, activeFilters } from "../utils/filterJobs.js";
import { fetchProfileLocation } from "../api/profile.js";
import { useAuthenticatedUser } from "../hooks/useAuthenticatedUser.ts";

const pill = "border-[1.5px] border-black rounded-full px-4 py-0.5 bg-transparent outline-none";

// How many top matches to ask the backend for; the other filters narrow these down on the page.
const JOBS_TO_RANK = 50;

// The user's filters are kept in this tab's session storage, so opening a job and coming back
// (or refreshing) doesn't reset them. Keyed by user so another login in the same tab starts fresh.
const savedFiltersKey = (userId) => `jobs-filters:${userId ?? "anonymous"}`;

function loadSavedFilters(userId) {
  try {
    const saved = JSON.parse(sessionStorage.getItem(savedFiltersKey(userId)));
    // Fill in any filter added since it was saved
    return saved ? { filters: { ...EMPTY_FILTERS, ...saved.filters }, open: Boolean(saved.open) } : null;
  } catch {
    return null; // storage blocked or unreadable: start fresh
  }
}

function saveFilters(userId, filters, open) {
  try {
    sessionStorage.setItem(savedFiltersKey(userId), JSON.stringify({ filters, open }));
  } catch {
    // storage blocked: filters just won't survive leaving the page
  }
}

// Multi-select dropdown of position types; none selected means any type.
function PositionTypeSelect({ selected, onChange }) {
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  // Close when clicking anywhere outside the dropdown.
  useEffect(() => {
    if (!open) return;
    const close = (e) => ref.current && !ref.current.contains(e.target) && setOpen(false);
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, [open]);

  const toggle = (type) =>
    onChange(selected.includes(type) ? selected.filter((t) => t !== type) : [...selected, type]);

  return (
    <div ref={ref} className="relative">
      <button
        type="button"
        id="position-type"
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => setOpen((o) => !o)}
        className={`${pill} flex items-center justify-between gap-4 w-[340px] text-left`}
      >
        <span className={`truncate ${selected.length ? "" : "text-[#8a8a8a]"}`}>
          {selected.length ? selected.join(", ") : "Any"}
        </span>
        <ChevronDownIcon className={`w-6 h-6 shrink-0 transition-transform ${open ? "rotate-180" : ""}`} />
      </button>
      {open && (
        <ul
          role="listbox"
          aria-multiselectable="true"
          className="absolute z-10 mt-2 w-full m-0 p-2 list-none bg-white border-[1.5px] border-black rounded-2xl shadow-md"
        >
          {POSITION_TYPES.map((type) => (
            <li key={type}>
              <label className="flex items-center gap-3 px-3 py-1.5 rounded-lg cursor-pointer hover:bg-[#f3f3f3]">
                <input
                  type="checkbox"
                  checked={selected.includes(type)}
                  onChange={() => toggle(type)}
                  className="w-5 h-5 accent-[#E75A8F]"
                />
                {type}
              </label>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function Filters({ filters, update, locationHint }) {
  return (
    <div className="mt-6 flex flex-col gap-8 text-[22px]">
      <LocationBar
        location={filters.location}
        radius={filters.radius}
        onLocationChange={(location) => update({ location })}
        onRadiusChange={(radius) => update({ radius })}
        placeholder={locationHint || "West Lafayette, IN"}
      />

      <div className="flex flex-wrap items-center gap-x-3 gap-y-3">
        <label htmlFor="salary-min" className="font-bold mr-2">
          Salary:
        </label>
        <span>$</span>
        <input
          id="salary-min"
          inputMode="numeric"
          placeholder="60,000"
          value={filters.salaryMin}
          onChange={(e) => update({ salaryMin: e.target.value })}
          className={`${pill} w-[150px]`}
        />
        <span className="font-bold mx-2">to</span>
        <span>$</span>
        <input
          aria-label="Maximum salary"
          inputMode="numeric"
          placeholder="100,000"
          value={filters.salaryMax}
          onChange={(e) => update({ salaryMax: e.target.value })}
          className={`${pill} w-[150px]`}
        />
        <label htmlFor="salary-per" className="font-bold mx-2">
          per
        </label>
        <div className="relative">
          <select
            id="salary-per"
            value={filters.salaryPer}
            onChange={(e) => update({ salaryPer: e.target.value })}
            className={`${pill} w-[150px] cursor-pointer appearance-none`}
          >
            <option>Year</option>
            <option>Month</option>
            <option>Hour</option>
          </select>
          <ChevronDownIcon className="w-6 h-6 absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none" />
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-x-3 gap-y-3">
        <label htmlFor="position-type" className="font-bold">
          Position Type:
        </label>
        <PositionTypeSelect selected={filters.positionTypes} onChange={(positionTypes) => update({ positionTypes })} />
      </div>

      <div className="flex flex-wrap items-center gap-x-8 gap-y-6">
        <div className="flex items-center gap-6">
          <label htmlFor="position-name" className="font-bold whitespace-nowrap">
            Position Name:
          </label>
          <input
            id="position-name"
            placeholder="Software Engineer"
            value={filters.positionName}
            onChange={(e) => update({ positionName: e.target.value })}
            className={`${pill} w-[300px] px-8`}
          />
        </div>
        <div className="flex items-center gap-6">
          <label htmlFor="company-name" className="font-bold whitespace-nowrap">
            Company Name:
          </label>
          <input
            id="company-name"
            placeholder="ACME Corporation"
            value={filters.companyName}
            onChange={(e) => update({ companyName: e.target.value })}
            className={`${pill} w-[300px] px-8`}
          />
        </div>
      </div>
    </div>
  );
}

// Jobs page (Jobs and Search merged): opens with the user's top matches from everywhere,
// with every filter empty. Filters narrow the list; it stays sorted by compatibility.
export default function Jobs() {
  const [jobs, setJobs] = useState(null);
  const [error, setError] = useState(null);
  // The profile's "City, ST", shown as a hint in the Location box
  const [profileLocation, setProfileLocation] = useState("");
  // Starting filters: all empty, so the user sees their most compatible jobs. Null until the profile loads.
  const [defaults, setDefaults] = useState(null);
  const [filters, setFilters] = useState(null);
  const [filtersOpen, setFiltersOpen] = useState(false);
  // The location the jobs were fetched for, updated shortly after the user stops typing.
  const [fetchedLocation, setFetchedLocation] = useState(null);
  const { getAccessTokenSilently, isLoading, isAuthenticated, user } = useAuthenticatedUser();
  const userId = user?.sub;

  // Load the profile's location (a hint for the Location box), then the user's saved filters if any.
  useEffect(() => {
    if (isLoading) return;
    if (!isAuthenticated) {
      setError("Sign in to see recommendations");
      return;
    }
    setError(null);
    let cancelled = false;
    getAccessTokenSilently()
      .then(fetchProfileLocation)
      .catch((err) => {
        console.error(err);
        return ""; // no saved location: start from jobs everywhere
      })
      .then((location) => {
        if (cancelled) return;
        // Start with jobs from everywhere; the profile's city is only a hint in the Location box.
        setProfileLocation(location);
        setDefaults(EMPTY_FILTERS);
        const saved = loadSavedFilters(userId);
        setFilters(saved?.filters ?? EMPTY_FILTERS);
        setFiltersOpen(saved?.open ?? false);
      });
    return () => {
      cancelled = true;
    };
  }, [getAccessTokenSilently, isLoading, isAuthenticated, userId]);

  // Save every change so the filters are still there after opening a job.
  useEffect(() => {
    if (filters) saveFilters(userId, filters, filtersOpen);
  }, [userId, filters, filtersOpen]);

  // Ask the backend again when the location changes, 400 ms after the user stops typing.
  const location = filters?.location;
  useEffect(() => {
    if (location == null) return;
    const timer = setTimeout(() => setFetchedLocation(location.trim()), 400);
    return () => clearTimeout(timer);
  }, [location]);

  // The backend ranks open jobs in that city by compatibility, best first.
  useEffect(() => {
    if (fetchedLocation == null) return;
    let cancelled = false;
    setJobs(null);
    setError(null);
    getAccessTokenSilently()
      .then((token) => fetchJobs(token, { location: fetchedLocation, pageSize: JOBS_TO_RANK }))
      .then((list) => !cancelled && setJobs(list))
      .catch((err) => {
        console.error(err);
        if (!cancelled) setError("Couldn't load jobs. Is the backend running?");
      });
    return () => {
      cancelled = true;
    };
  }, [fetchedLocation, getAccessTokenSilently]);

  const update = (changes) => setFilters((current) => ({ ...current, ...changes }));
  const results =
    jobs && filters && filterJobs(jobs, filters).sort((a, b) => (b.compatibility ?? 0) - (a.compatibility ?? 0));
  const active = filters ? activeFilters(filters) : [];
  const changed = filters && defaults && JSON.stringify(filters) !== JSON.stringify(defaults);
  const locationChanged =
    filters && defaults && (filters.location !== defaults.location || String(filters.radius) !== String(defaults.radius));

  return (
    <div className="min-h-screen bg-white">
      <Navbar />
      <main className="page-zoom max-w-[1400px] mx-auto px-6 pb-16">
        <h1 className="text-center text-[56px] font-bold mt-24 mb-8">Here are the Best Jobs For You:</h1>
        <div className="mb-12">
          <JobListLinks />
        </div>

        {filters && (
          <div className="max-w-[1100px] mx-auto">
            <form role="search" onSubmit={(e) => e.preventDefault()} className="flex items-center border-[1.5px] border-black rounded-full px-8 py-2 text-[26px]">
              <input
                type="search"
                aria-label="Search jobs by keyword"
                placeholder="Keywords"
                value={filters.keywords}
                onChange={(e) => update({ keywords: e.target.value })}
                className="flex-1 min-w-0 bg-transparent outline-none"
              />
              <SearchIcon className="w-8 h-8 text-[#8a8a8a] shrink-0" />
            </form>

            <div className="mt-12 flex flex-wrap items-center gap-6">
              <button
                type="button"
                aria-expanded={filtersOpen}
                onClick={() => setFiltersOpen((open) => !open)}
                className="inline-flex items-center gap-3 bg-black text-white text-xl font-bold rounded-2xl px-5 py-2.5"
              >
                <FunnelIcon className="w-6 h-6" />
                Filters
                <ChevronDownIcon className={`w-5 h-5 transition-transform ${filtersOpen ? "rotate-180" : ""}`} />
              </button>
              {/* Says where the starting jobs come from; hidden once the user changes the location or radius */}
              {!locationChanged && (
                <p className="m-0 text-lg text-[#8a8a8a]">Showing your top jobs everywhere</p>
              )}
              {changed && (
                <button
                  type="button"
                  onClick={() => setFilters(defaults)}
                  className="text-lg text-[#8a8a8a] hover:text-[#E75A8F] underline underline-offset-4"
                >
                  Reset filters
                </button>
              )}
            </div>

            {filtersOpen && <Filters filters={filters} update={update} locationHint={profileLocation} />}
          </div>
        )}

        <hr className="border-0 border-t-[1.5px] border-black mt-8 mb-6" />

        <div className="flex flex-col gap-8 px-12" aria-live="polite">
          {error && <p className="text-2xl">{error}</p>}
          {!error && !results && <p className="text-2xl text-[#8a8a8a]">Loading jobs…</p>}
          {!error && results?.length === 0 && (
            <EmptyJobsState>
              {active.length ? (
                <>
                  <p>Try removing a filter or broadening your search:</p>
                  <div className="mt-4 flex flex-wrap justify-center gap-3">
                    {active.map(({ label, reset }) => (
                      <button
                        key={label}
                        type="button"
                        onClick={() => update(reset)}
                        aria-label={`Remove filter ${label}`}
                        className="inline-flex items-center gap-2 border-[1.5px] border-black rounded-full px-4 py-1 text-lg text-black hover:border-[#E75A8F] hover:text-[#E75A8F]"
                      >
                        {label}
                        <span aria-hidden="true">×</span>
                      </button>
                    ))}
                  </div>
                  <button
                    type="button"
                    onClick={() => setFilters(EMPTY_FILTERS)}
                    className="mt-6 bg-black text-white text-xl font-bold rounded-2xl px-6 py-2.5 hover:bg-[#E75A8F]"
                  >
                    Clear all filters
                  </button>
                </>
              ) : (
                <p>There are no job listings yet. Check back soon — new jobs are added regularly.</p>
              )}
            </EmptyJobsState>
          )}
          {!error && results?.map((job) => (
            <JobCard key={job.id} job={job} />
          ))}
        </div>
      </main>
    </div>
  );
}
