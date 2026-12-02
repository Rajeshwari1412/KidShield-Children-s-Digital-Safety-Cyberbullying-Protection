import React from "react";
import { Link } from "react-router-dom";
import { ShieldAlert, Compass } from "lucide-react";

export const UnauthorizedPage: React.FC = () => (
  <div className="mx-auto max-w-md py-16 text-center">
    <ShieldAlert className="mx-auto h-14 w-14 text-amber-500" />
    <h1 className="mt-4 text-2xl font-bold text-slate-900">Access Restricted</h1>
    <p className="mt-2 text-sm text-slate-600">
      You do not have permission to view this page. KidShield keeps student, parent, teacher, and
      admin areas strictly separated to protect privacy.
    </p>
    <Link
      to="/"
      className="mt-6 inline-block rounded-xl bg-shield-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-shield-700"
    >
      Go Back Home
    </Link>
  </div>
);

export const NotFoundPage: React.FC = () => (
  <div className="mx-auto max-w-md py-16 text-center">
    <Compass className="mx-auto h-14 w-14 text-shield-500" />
    <h1 className="mt-4 text-2xl font-bold text-slate-900">Page Not Found</h1>
    <p className="mt-2 text-sm text-slate-600">
      We could not find that page. Use the button below to return safely.
    </p>
    <Link
      to="/"
      className="mt-6 inline-block rounded-xl bg-shield-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-shield-700"
    >
      Return Home
    </Link>
  </div>
);
