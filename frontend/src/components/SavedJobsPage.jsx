import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import Navbar from "./Navbar.jsx";
import JobCard from "./JobCard.jsx";
import { fetchSavedJobs, setSaved } from "../api/savedJobs.js";
import { useAuthenticatedUser } from "../hooks/useAuthenticatedUser.ts";

// A page listing one of the user's saved job lists ("bookmarks" or "applied"),
// with the same cards as the Jobs page. With `removable`, each card has a Remove button
// that takes the job off the list.
export default function SavedJobsPage({ list, title, emptyMessage, removable = false }) {
  const [jobs, setJobs] = useState(null);
  const [error, setError] = useState(null);
  const [removeError, setRemoveError] = useState(null);
  const { getAccessTokenSilently, isAuthenticated, isLoading } = useAuthenticatedUser();

  useEffect(() => {
    if (isLoading) return;
    if (!isAuthenticated) {
      setError("Sign in to see your jobs.");
      return;
    }
    setError(null);
    getAccessTokenSilently()
      .then((token) => fetchSavedJobs(list, token))
      .then(setJobs)
      .catch((err) => {
        console.error(err);
        setError("Couldn't load your jobs. Is the backend running?");
      });
  }, [list, isLoading, isAuthenticated, getAccessTokenSilently]);

  const remove = async (job) => {
    setRemoveError(null);
    try {
      await setSaved(list, job.id, false, await getAccessTokenSilently());
      setJobs((current) => current.filter((j) => j.id !== job.id));
    } catch (err) {
      console.error(err);
      setRemoveError(`Couldn't remove ${job.title}. Try again.`);
    }
  };

  return (
    <div className="min-h-screen bg-white">
      <Navbar />
      <main className="max-w-[1400px] mx-auto px-6 pb-16">
        <h1 className="text-center text-[56px] font-bold mt-24 mb-16">{title}</h1>

        <div className="flex flex-col gap-8 px-12">
          {error && <p className="text-2xl">{error}</p>}
          {!error && !jobs && <p className="text-2xl text-[#8a8a8a]">Loading jobs…</p>}
          {jobs?.length === 0 && (
            <div role="status" className="flex flex-col items-center text-center py-24">
              <p className="m-0 text-[34px] font-bold">{emptyMessage}</p>
              <Link
                to="/jobs"
                className="mt-6 bg-[#E066A3] hover:bg-[#d4508f] text-white text-2xl font-bold rounded-3xl px-12 py-2 transition-colors no-underline"
              >
                Top Jobs for you
              </Link>
            </div>
          )}
          {removeError && (
            <p role="alert" className="m-0 text-xl text-[#C0504D]">
              {removeError}
            </p>
          )}
          {jobs?.map((job) =>
            removable ? (
              <div key={job.id} className="flex flex-col gap-2">
                <JobCard job={job} />
                <button
                  type="button"
                  onClick={() => remove(job)}
                  aria-label={`Remove ${job.title} from this list`}
                  className="self-end bg-black hover:bg-[#E066A3] text-white text-xl font-bold rounded-full px-8 py-1.5 transition-colors"
                >
                  Remove
                </button>
              </div>
            ) : (
              <JobCard key={job.id} job={job} />
            )
          )}
        </div>
      </main>
    </div>
  );
}
