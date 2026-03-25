// ── Shared domain types ───────────────────────────────────────

export type UserRole = 'CITIZEN' | 'MANAGER';

// ── Auth ──────────────────────────────────────────────────────

export interface RegisterRequest {
  full_name: string;
  password: string;
  phone_number: string;
  role: UserRole;
  shelter?: CreateShelterRequest;
}

export interface RegisterResponse {
  id: string;
  full_name: string;
  phone_number: string;
  role: UserRole;
  no_show_count: number;
}

export interface LoginRequest {
  phone_number: string;
  password: string;
}

export interface LoginResponse {
  id: string;
  full_name: string;
  phone_number: string;
  role: UserRole;
  is_blocked: boolean;
  no_show_count: number;
  shelter_id?: string;
}

/** PATCH /users/self — only send keys the user changed (all fields optional on wire). */
export interface UpdateProfileRequest {
  full_name?: string;
  phone_number?: string;
  password?: string;
}

/** Response from PATCH /users/self */
export interface UpdateProfileResponse {
  id: string;
  full_name: string;
  phone_number: string;
}

// ── Shelter ───────────────────────────────────────────────────

export type ShelterStatus = 'OPEN' | 'CLOSED' | 'FULL';

export interface ShelterAddress {
  street: string;
  city: string;
  zip_code: string;
}

export interface CreateShelterRequest {
  name: string;
  address: ShelterAddress;
  latitude: number;
  longitude: number;
  max_capacity: number;
  status: ShelterStatus;
  is_wheelchair_accessible: boolean;
  contact_phone: string;
  pet_friendly: boolean;
  opening_hours?: string;
}

export interface ShelterResponse {
  id: string;
  name: string;
  address: ShelterAddress;
  latitude: number;
  longitude: number;
  max_capacity: number;
  status: ShelterStatus;
  is_wheelchair_accessible: boolean;
  contact_phone: string;
  pet_friendly: boolean;
  opening_hours: string;
}

export interface SheltersListResponse {
  shelters: ShelterResponse[];
}
