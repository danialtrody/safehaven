import { useAuth } from "../context/AuthContext";

export const CreateShelterPage = () => {
  const { user } = useAuth();

  if (user?.role !== "MANAGER") {
    return <p>Manager access required.</p>;
  }

  return (
    <div>
      <h2>Create Shelter</h2>
      <p>Form goes here.</p>
    </div>
  );
};
