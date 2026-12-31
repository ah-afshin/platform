import { TeachingDetail } from "../../../components/teaching";

export default async function TeachingPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <TeachingDetail key={id} id={id} />;
}
