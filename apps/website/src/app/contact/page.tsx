"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { Button } from "@/components/ui/button";

const contactSchema = z.object({
  name: z.string().min(2, "Name must be at least 2 characters"),
  email: z.string().email("Please enter a valid email address"),
  company: z.string().min(2, "Company name is required"),
  message: z.string().min(10, "Message must be at least 10 characters"),
});

type ContactFormValues = z.infer<typeof contactSchema>;

export default function ContactPage() {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<ContactFormValues>({
    resolver: zodResolver(contactSchema),
  });

  const onSubmit = (data: ContactFormValues) => {
    const subject = encodeURIComponent(`Contact Request: ${data.company}`);
    const body = encodeURIComponent(
      `Name: ${data.name}\n` +
      `Email: ${data.email}\n` +
      `Company: ${data.company}\n\n` +
      `Message:\n${data.message}`
    );
    
    window.location.href = `mailto:contact@purplehornbill.com?subject=${subject}&body=${body}`;
  };

  return (
    <div className="min-h-screen bg-background pt-32 pb-16 flex items-center justify-center">
      <div className="container-site max-w-xl">
        <div className="mb-10 text-center">
          <h1 className="font-heading text-4xl font-bold text-foreground mb-4">Contact Sales</h1>
          <p className="text-muted-foreground">
            Have questions? Our team is here to help.
          </p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-6 bg-secondary/30 p-8 rounded-xl border border-border">
          <div className="space-y-2">
            <label htmlFor="name" className="text-sm font-medium text-foreground">Full Name *</label>
            <input
              {...register("name")}
              id="name"
              className="w-full bg-background border border-border rounded-md px-4 py-2 text-foreground focus:outline-none focus:ring-2 focus:ring-primary/50"
              placeholder="John Doe"
            />
            {errors.name && <p className="text-destructive text-xs">{errors.name.message}</p>}
          </div>

          <div className="space-y-2">
            <label htmlFor="email" className="text-sm font-medium text-foreground">Work Email *</label>
            <input
              {...register("email")}
              id="email"
              type="email"
              className="w-full bg-background border border-border rounded-md px-4 py-2 text-foreground focus:outline-none focus:ring-2 focus:ring-primary/50"
              placeholder="john@company.com"
            />
            {errors.email && <p className="text-destructive text-xs">{errors.email.message}</p>}
          </div>

          <div className="space-y-2">
            <label htmlFor="company" className="text-sm font-medium text-foreground">Company *</label>
            <input
              {...register("company")}
              id="company"
              className="w-full bg-background border border-border rounded-md px-4 py-2 text-foreground focus:outline-none focus:ring-2 focus:ring-primary/50"
              placeholder="Acme Corp"
            />
            {errors.company && <p className="text-destructive text-xs">{errors.company.message}</p>}
          </div>

          <div className="space-y-2">
            <label htmlFor="message" className="text-sm font-medium text-foreground">Message *</label>
            <textarea
              {...register("message")}
              id="message"
              rows={4}
              className="w-full bg-background border border-border rounded-md px-4 py-2 text-foreground focus:outline-none focus:ring-2 focus:ring-primary/50 resize-none"
              placeholder="How can we help you?"
            />
            {errors.message && <p className="text-destructive text-xs">{errors.message.message}</p>}
          </div>

          <Button type="submit" className="w-full" size="lg" disabled={isSubmitting}>
            Send Message
          </Button>
        </form>
      </div>
    </div>
  );
}
