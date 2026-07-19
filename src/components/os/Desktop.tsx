"use client";

import React, { useState, useEffect } from "react";
import { Onboarding } from "./Onboarding";
import { useSession } from "next-auth/react";
import { FounderDesktop } from "./FounderDesktop";
import { InvestorDesktop } from "./InvestorDesktop";

export const Desktop = () => {
  const { data: session } = useSession();
  const [onboarded, setOnboarded] = useState<boolean>(false);
  const [userRole, setUserRole] = useState<string>("investor");
  const [loading, setLoading] = useState<boolean>(true);

  const userEmail = session?.user?.email;

  useEffect(() => {
    if (!userEmail) {
      setLoading(false);
      setOnboarded(false);
      return;
    }

    let cancelled = false;
    setLoading(true);
    setOnboarded(false);

    fetch(`/api/profile/${encodeURIComponent(userEmail)}`)
      .then((res) => res.json())
      .then((data) => {
        if (cancelled) return;
        if (data && data.onboarded) {
          setOnboarded(true);
          setUserRole(data.role || "investor");
        } else {
          setOnboarded(false);
        }
      })
      .catch(() => {
        if (!cancelled) setOnboarded(false);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [userEmail]);

  const handleOnboardingComplete = (role: string) => {
    setOnboarded(true);
    setUserRole(role);
  };

  if (loading) {
    return (
      <div className="flex h-screen w-screen items-center justify-center bg-black">
        <div className="animate-pulse text-gold-400 text-sm">Initializing Workstation...</div>
      </div>
    );
  }

  return (
    <>
      {!onboarded && <Onboarding onComplete={handleOnboardingComplete} />}

      {onboarded && (
        userRole === "founder" ? <FounderDesktop /> : <InvestorDesktop />
      )}
    </>
  );
};
