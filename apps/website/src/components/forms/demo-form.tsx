"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";

const schema = z.object({
  name: z.string().min(2, "Name is required"),
  email: z.string().email("Valid email required"),
  company: z.string().min(2, "Company is required"),
  companySize: z.enum(["1-50", "51-200", "201-1000", "1000+"], {
    errorMap: () => ({ message: "Select company size" }),
  }),
  tools: z.string().optional(),
  painPoint: z.string().min(10, "Please describe your primary pain point"),
});

type FormData = z.infer<typeof schema>;

const inputClass =
  "w-full rounded-[var(--radius-md)] border border-border bg-surface px-4 py-3 text-text-primary transition-colors focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20";

export function DemoForm() {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitSuccessful },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  const onSubmit = (data: FormData) => {
    console.info("Demo request:", data);
  };

  if (isSubmitSuccessful) {
    return (
      <div role="status" className="rounded-[var(--radius-lg)] bg-primary/10 p-8 text-center">
        <p className="font-heading text-xl font-semibold text-primary">Thank you!</p>
        <p className="mt-2 text-text-secondary">We&apos;ll be in touch within one business day.</p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6" noValidate>
      <div className="grid gap-6 sm:grid-cols-2">
        <div>
          <label htmlFor="name" className="mb-2 block text-sm font-medium">
            Full name
          </label>
          <input {...register("name")} id="name" className={inputClass} autoComplete="name" aria-invalid={!!errors.name} />
          {errors.name && <p className="mt-1 text-sm text-red-600" role="alert">{errors.name.message}</p>}
        </div>
        <div>
          <label htmlFor="email" className="mb-2 block text-sm font-medium">
            Work email
          </label>
          <input {...register("email")} id="email" type="email" className={inputClass} autoComplete="email" aria-invalid={!!errors.email} />
          {errors.email && <p className="mt-1 text-sm text-red-600" role="alert">{errors.email.message}</p>}
        </div>
      </div>

      <div className="grid gap-6 sm:grid-cols-2">
        <div>
          <label htmlFor="company" className="mb-2 block text-sm font-medium">
            Company
          </label>
          <input {...register("company")} id="company" className={inputClass} aria-invalid={!!errors.company} />
          {errors.company && <p className="mt-1 text-sm text-red-600" role="alert">{errors.company.message}</p>}
        </div>
        <div>
          <label htmlFor="companySize" className="mb-2 block text-sm font-medium">
            Company size
          </label>
          <select {...register("companySize")} id="companySize" className={inputClass} defaultValue="" aria-invalid={!!errors.companySize}>
            <option value="" disabled>
              Select size
            </option>
            <option value="1-50">1–50</option>
            <option value="51-200">51–200</option>
            <option value="201-1000">201–1,000</option>
            <option value="1000+">1,000+</option>
          </select>
          {errors.companySize && <p className="mt-1 text-sm text-red-600" role="alert">{errors.companySize.message}</p>}
        </div>
      </div>

      <div>
        <label htmlFor="tools" className="mb-2 block text-sm font-medium">
          Current tools (optional)
        </label>
        <input {...register("tools")} id="tools" className={inputClass} placeholder="e.g. Jenkins, AWS, Datadog" />
      </div>

      <div>
        <label htmlFor="painPoint" className="mb-2 block text-sm font-medium">
          Primary pain point
        </label>
        <textarea {...register("painPoint")} id="painPoint" rows={4} className={`${inputClass} resize-y`} aria-invalid={!!errors.painPoint} />
        {errors.painPoint && <p className="mt-1 text-sm text-red-600" role="alert">{errors.painPoint.message}</p>}
      </div>

      <Button type="submit" size="lg">
        Request Demo
      </Button>
    </form>
  );
}
