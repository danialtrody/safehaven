export type UserRole = "CITIZEN" | "MANAGER";

export interface User {
  id: string;
  full_name: string;
  phone_number: string;
  role: UserRole;
  is_blocked: boolean;
  no_show_count: number;
  shelter_id?: string;
}

export type Address = {
  street: string;
  city: string;
  zip_code: string;
};

export type ShelterStatus = "OPEN_AVAILABLE" | "OPEN_FULL" | "CLOSED";

export interface Shelter {
  id: string;
  name: string;
  address: Address;
  latitude: number;
  longitude: number;
  max_capacity: number;
  status: ShelterStatus;
  is_wheelchair_accessible: boolean;
  pet_friendly: boolean;
  contact_phone: string;
  opening_hours: string;
}


type BaseRegister = {
  full_name: string;
  phone_number: string;
  password: string;
};

type RegisterCitizen = BaseRegister & {
  role: "CITIZEN";
};

type RegisterManager = BaseRegister & {
  role: "MANAGER";
  shelter: {
    name: string;
    address: Address;
    latitude: number;
    longitude: number;
    max_capacity: number;
    status: ShelterStatus;
    is_wheelchair_accessible: boolean;
    pet_friendly: boolean;
    contact_phone: string;
    opening_hours: string;
  };
};

export type RegisterPayload = RegisterCitizen | RegisterManager;
