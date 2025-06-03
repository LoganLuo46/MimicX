import { useIdleLogout } from '../hooks/useIdleLogout';
import { useAuth } from '../context/AuthContext';

const IdleLogoutWatcher = () => {
  const { logout, loggedIn } = useAuth();
  useIdleLogout(logout, loggedIn);
  return null;
};

export default IdleLogoutWatcher;
