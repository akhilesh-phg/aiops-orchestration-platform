"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "@/components/ui/button";

const schema = z.object({
  name: z.string().min(2, "Name is required"),
  email: z.string().email("Valid email required"),
  subject: z.string().min(3, "Subject is required"),
  message: z.string().min(10, "Message must be at least 10 characters"),
});

type FormData = z.infer<typeof schema>;

const inputClass =
  "w-full rounded-[var(--radius-md)] border border-border bg-surface px-4 py-3 text-text-primary transition-colors focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20";

export function ContactForm() {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitSuccessful },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  const onSubmit = (data: FormData) => {
    console.info("Contact:", data);
  };

  if (isSubmitSuccessful) {
    return (
      <div role="status" className="rounded-[var(--radius-lg)] bg-primary/10 p-8 text-center">
        <p className="font-heading text-xl font-semibold text-primary">Message sent!</p>
        <p className="mt-2 text-text-secondary">We&apos;ll respond within two business days.</p>
      </div>
    );
  }

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6" noValidate>
      <div className="grid gap-6 sm:grid-cols-2">
        <div>
          <label htmlFor="contact-name" className="mb-2 block text-sm font-medium">
            Name
          </label>
          <input {...register("name")} id="contact-name" className={inputClass} autoComplete="name" />
          {errors.name && <p className="mt-1 text-sm text-red-600" role="alert">{errors.name.message}</p>}
        </div>
        <div>
          <label htmlFor="contact-email" className="mb-2 block text-sm font-medium">
            Email
          </label>
          <input {...register("email")} id="contact-email" type="email" className={inputClass} autoComplete="email" />
          {errors.email && <p className="mt-1 text-sm text-red-600" role="alert">{errors.email.message}</p>}
        </div>
      </div>
      <div>
        <label htmlFor="contact-subject" className="mb-2 block text-sm font-medium">
          Subject
        </label>
        <input {...register("subject")} id="contact-subject" className={inputClass} />
        {errors.subject && <p className="mt-1 text-sm text-red-600" role="alert">{errors.subject.message}</p>}
      </div>
      <div>
        <label htmlFor="contact-message" className="mb-2 block text-sm font-medium">
          Message
        </label>
        <textarea {...register("message")} id="contact-message" rows={5} className={`${inputClass} resize-y`} />
        {errors.message && <p className="mt-1 text-sm text-red-600" role="alert">{errors.message.message}</p>}
      </div>
      <Button type="submit" size="lg">
        Send Message
      </Button>
    </form>
  );
}
