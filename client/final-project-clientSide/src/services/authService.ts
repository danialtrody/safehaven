import type { RegisterPayload, Shelter, User } from "../types/auth/types";

let db = JSON.parse(localStorage.getItem("db") || "null") || {
  users: [],
  passwords: {} as Record<string, string>,
  shelters: [] as Shelter[],
};

// תמיכה ב-DB ישן שנטען בלי shelters
if (!db.shelters) db.shelters = [];

function saveDB() {
  localStorage.setItem("db", JSON.stringify(db));
}

export function fakeRegister(payload: RegisterPayload): Promise<User> {
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      const exists = db.users.find(
        (u: User) => u.phone_number === payload.phone_number
      );

      if (exists) {
        return reject({ message: "User already exists" });
      }

      const newUser: User = {
        id: crypto.randomUUID(),
        full_name: payload.full_name,
        phone_number: payload.phone_number,
        role: payload.role,
        is_blocked: false,
        no_show_count: 0,
      };

      if (payload.role === "MANAGER") {
        const newShelter: Shelter = {
          id: crypto.randomUUID(),
          ...payload.shelter,
        };
        db.shelters.push(newShelter);
        newUser.shelter_id = newShelter.id;
      }

      db.users.push(newUser);
      db.passwords[newUser.id] = payload.password;

      saveDB();
      resolve(newUser);
    }, 500);
  });
}

export function getShelterById(id: string): Promise<Shelter> {
  return new Promise((resolve, reject) => {
    const shelter = db.shelters.find((s: Shelter) => s.id === id);
    if (!shelter) return reject({ message: "Shelter not found" });
    resolve(shelter);
  });
}

export function updateShelter(id: string, updates: Partial<Shelter>): Promise<Shelter> {
  return new Promise((resolve, reject) => {
    const index = db.shelters.findIndex((s: Shelter) => s.id === id);
    if (index === -1) return reject({ message: "Shelter not found" });
    db.shelters[index] = { ...db.shelters[index], ...updates };
    saveDB();
    resolve(db.shelters[index]);
  });
}

export function fakeLogin(phone: string, password: string): Promise<User> {
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      const user = db.users.find(
        (u: User) => u.phone_number === phone
      );

      if (!user) {
        return reject({ message: "User not found" });
      }

      if (db.passwords[user.id] !== password) {
        return reject({ message: "Wrong password" });
      }

      resolve(user);
    }, 500);
  });
}