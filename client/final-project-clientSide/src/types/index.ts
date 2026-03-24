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

// ── Need ──────────────────────────────────────────────────────

export interface Need {
  id: string;
  name: string;
  category: string;
  required_quantity: number;
}

// ── Pledge ────────────────────────────────────────────────────

export interface PledgeResponse {
  id: string;
  quantity: number;
  status: 'ACTIVE';
  deadline: string;
}
