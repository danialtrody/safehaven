import { useEffect, useState } from 'react';
import { shelterApi } from '../api/shelter';
import type { ShelterResponse } from '../types';

export default function SheltersList() {
  const [shelters, setShelters] = useState<ShelterResponse[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadShelters() {
      try {
        const data = await shelterApi.getAll();
        setShelters(data);
      } catch (error) {
        console.error(error);
      } finally {
        setLoading(false);
      }
    }

    loadShelters();
  }, []);

  if (loading) {
    return <p>Loading shelters...</p>;
  }

  return (
    <div>
      <h2>Shelters</h2>

      {shelters.length === 0 && <p>No shelters found</p>}

      {shelters.map((shelter) => (
        <div key={shelter.id} style={{ border: "1px solid #ccc", padding: "10px", marginBottom: "10px" }}>
          <h3>{shelter.name}</h3>

          <p>
            {shelter.address.street}, {shelter.address.city}
          </p>

          <p>Status: {shelter.status}</p>
          <p>Capacity: {shelter.max_capacity}</p>
          <p>Phone: {shelter.contact_phone}</p>
        </div>
      ))}
    </div>
  );
}