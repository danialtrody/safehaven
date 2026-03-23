import { z } from "zod";

export const phoneNumber = z
  .string()
  .regex(/^\+?[0-9]{9,15}$/, "Invalid phone number");

export const shelterSchema = z.object({
  name: z.string().min(2, "Shelter name must be at least 2 characters").max(100, "Shelter name must be at most 100 characters"),
  address: z.object({
    street: z.string().min(2, "Street is required").max(100, "Street must be at most 100 characters"),
    city: z.string().min(2, "City is required").max(50, "City must be at most 50 characters"),
    zip_code: z.string().regex(/^\d{5,10}$/, "Zip code must be 5-10 digits"),
  }),
  latitude: z.coerce
    .number()
    .min(-90, "Latitude must be between -90 and 90")
    .max(90, "Latitude must be between -90 and 90"),
  longitude: z.coerce
    .number()
    .min(-180, "Longitude must be between -180 and 180")
    .max(180, "Longitude must be between -180 and 180"),
  max_capacity: z.coerce.number().int().min(1, "Capacity must be at least 1"),
  status: z.enum(["OPEN", "CLOSED", "FULL"], { message: "Status is required" }),
  is_wheelchair_accessible: z.boolean(),
  contact_phone: phoneNumber,
  pet_friendly: z.boolean(),
  opening_hours: z.string().max(100, "Opening hours must be at most 100 characters").optional(),
});

export type ShelterFormData = z.infer<typeof shelterSchema>;
