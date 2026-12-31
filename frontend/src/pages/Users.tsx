import { useEffect, useState } from "react";
import { api } from "../api";
import { Badge, Empty, ErrorMsg, Page } from "../components/ui";
import { useAuth } from "../auth";

export function UsersPage() {
  const { user } = useAuth();
  const [users, setUsers] = useState<any[]>([]);
  const [activity, setActivity] = useState<any[]>([]);
  const [error, setError] = useState("");
  const isAdmin = user?.role === "admin";

  useEffect(() => {
    if (!isAdmin) return;
    Promise.all([api.get<any[]>("/users"), api.get<any[]>("/users/activity")]).then(([u,a])=>{setUsers(u); setActivity(a);}).catch(e=>setError(e.message));
  }, [isAdmin]);

  if (!isAdmin) return <Page title="Users"><div className="card text-gray-400">Admin access required.</div></Page>;

  return (
    <Page title="User Management & Activity">
      {error && <ErrorMsg message={error} />}
      <div className="card">
        <h2 className="font-semibold mb-2">Users</h2>
        {users.length===0 ? <Empty message="No users." /> : (
          <table className="w-full text-sm"><thead className="text-gray-400"><tr><th className="text-left py-2">Username</th><th>Email</th><th>Role</th><th>Active</th><th>Created</th></tr></thead>
          <tbody>{users.map(u=>(<tr key={u.id} className="border-t border-gray-800"><td className="py-2">{u.username}</td><td className="text-gray-400">{u.email}</td><td><Badge status={u.role}/></td><td>{u.is_active?"yes":"no"}</td><td className="text-gray-400 text-xs">{new Date(u.created_at).toLocaleString()}</td></tr>))}</tbody></table>
        )}
      </div>
      <div className="card">
        <h2 className="font-semibold mb-2">Recent Activity</h2>
        {activity.length===0 ? <Empty message="No activity logged yet." /> : (
          <table className="w-full text-sm"><thead className="text-gray-400"><tr><th className="text-left py-2">Action</th><th>Resource</th><th>User</th><th>Time</th></tr></thead>
          <tbody>{activity.slice(0,50).map(a=>(<tr key={a.id} className="border-t border-gray-800"><td className="py-2">{a.action}</td><td className="text-gray-400">{a.resource_type} {a.resource_id?.slice(0,8)||""}</td><td className="font-mono text-xs">{a.user_id?.slice(0,8)||"-"}</td><td className="text-gray-400 text-xs">{new Date(a.created_at).toLocaleString()}</td></tr>))}</tbody></table>
        )}
      </div>
    </Page>
  );
}
