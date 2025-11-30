"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/contexts/AuthContext";
import { LoadingSpinner, PageLoader } from "@/components/ui/loading-spinner";

export default function DashboardPage() {
  const { user, isLoading } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!isLoading && user) {
      // Redirect based on role
      switch (user.role) {
        case "superuser":
          router.push("/dashboard/superuser");
          break;
        case "school_admin":
          router.push("/dashboard/school-admin");
          break;
        case "staff":
          router.push("/dashboard/staff");
          break;
        case "student":
          router.push("/dashboard/student");
          break;
        case "guard":
          router.push("/dashboard/visitors");
          break;
        default:
          router.push("/login");
      }
    }
  }, [user, isLoading, router]);

  return <LoadingSpinner />;
}
