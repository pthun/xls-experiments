import type { Route } from "./+types/index";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "~/components/ui/tabs";

export function meta({}: Route.MetaArgs) {
  return [
    { title: "Dashboard" },
    { name: "description", content: "Deferred Revenue and Prepaid Items" },
  ];
}

export default function Index() {
  return (
    <main className="p-4">
      <h1 className="text-2xl font-semibold mb-4">Reports</h1>
      <Tabs defaultValue="deferred" className="w-full">
        <TabsList>
          <TabsTrigger value="deferred">Deferred Revenue</TabsTrigger>
          <TabsTrigger value="prepaid">Prepaid Items</TabsTrigger>
        </TabsList>
        <div className="mt-4">
          <TabsContent value="deferred">
            <div className="text-sm text-muted-foreground">Deferred Revenue content</div>
          </TabsContent>
          <TabsContent value="prepaid">
            <div className="text-sm text-muted-foreground">Prepaid Items content</div>
          </TabsContent>
        </div>
      </Tabs>
    </main>
  );
}


