from __future__ import annotations

from snippets.common import source


JAVA_SNIPPETS: dict[str, str] = {
    "bounded_context": source("""
        class Main {
            static class SalesCustomer { String id; int leadScore; }
            static class BillingCustomer { String id; String taxId; }
            public static void main(String[] args) {
                SalesCustomer sales = new SalesCustomer(); sales.id="C1"; sales.leadScore=90;
                BillingCustomer billing = new BillingCustomer(); billing.id="C1"; billing.taxId="TAX-7";
                System.out.println(sales.leadScore+" "+billing.taxId);
            }
        }
    """),
    "api_gateway": source("""
        import java.util.*;
        class Main {
            static String gateway(String path,String token){
                if(!"valid".equals(token))return "401 unauthorized";
                Map<String,String> routes=Map.of("/orders","orders-service","/users","user-service");
                return routes.getOrDefault(path,"404 not found");
            }
            public static void main(String[] args){System.out.println(gateway("/orders","valid"));}
        }
    """),
    "bff": source("""
        import java.util.*;
        class Main {
            static Map<String,Object> mobileBff(String userId){
                String name="Madhu";List<Map<String,String>> orders=List.of(Map.of("id","O1","status","paid"));
                return Map.of("name",name,"orders",orders);
            }
            public static void main(String[] args){System.out.println(mobileBff("U1"));}
        }
    """),
    "strangler_fig": source("""
        import java.util.*;
        class Main {
            static String route(String path){
                Set<String> migrated=Set.of("/orders/new");
                return migrated.contains(path)?"new service handled "+path:"legacy handled "+path;
            }
            public static void main(String[] args){System.out.println(route("/orders/new"));System.out.println(route("/orders/old"));}
        }
    """),
    "request_reply": source("""
        import java.util.*;
        class Main {
            static boolean inventory(String sku){return Set.of("BOOK").contains(sku);}
            static String checkout(String sku,long timeoutMs)throws Exception{
                if(timeoutMs<=0)throw new RuntimeException("deadline expired");
                return "available="+inventory(sku);
            }
            public static void main(String[] args)throws Exception{System.out.println(checkout("BOOK",500));}
        }
    """),
    "async_messaging": source("""
        import java.util.*;
        class Main {
            public static void main(String[] args){
                Queue<String> messages=new ArrayDeque<>();
                messages.add("OrderCreated M1");
                String message=messages.remove();
                System.out.println("processed "+message);
            }
        }
    """),
    "publish_subscribe": source("""
        import java.util.*;
        import java.util.function.Consumer;
        class Main {
            static Map<String,List<Consumer<String>>> subscribers=new HashMap<>();
            static void publish(String topic,String event){subscribers.getOrDefault(topic,List.of()).forEach(h->h.accept(event));}
            public static void main(String[] args){
                subscribers.computeIfAbsent("OrderCreated",k->new ArrayList<>())
                    .addAll(List.of(e->System.out.println("email "+e),e->System.out.println("analytics "+e)));
                publish("OrderCreated","O1");
            }
        }
    """),
    "saga_choreography": source("""
        class Main {
            static void handle(String event){
                System.out.println(event);
                if(event.equals("OrderCreated"))handle("InventoryReserved");
                else if(event.equals("InventoryReserved"))handle("PaymentCharged");
            }
            public static void main(String[] args){handle("OrderCreated");}
        }
    """),
    "database_per_service": source("""
        import java.util.*;
        class Main {
            static Map<String,String> orderDb=Map.of("O1","created");
            static Map<String,String> billingDb=Map.of("I1","O1");
            public static void main(String[] args){
                System.out.println(orderDb.get("O1")+" "+billingDb.get("I1"));
            }
        }
    """),
    "transactional_outbox": source("""
        import java.util.*;
        class Main {
            static List<String> orders=new ArrayList<>(),outbox=new ArrayList<>();
            static void create(String orderId){orders.add(orderId);outbox.add("OrderCreated:"+orderId);}
            static void relay(){while(!outbox.isEmpty())System.out.println("publish "+outbox.remove(0));}
            public static void main(String[] args){create("O1");relay();}
        }
    """),
    "saga_orchestration": source("""
        class Main {
            static boolean reserve(){System.out.println("inventory reserved");return true;}
            static boolean charge(){System.out.println("payment charged");return true;}
            static boolean ship(){System.out.println("shipment scheduled");return true;}
            public static void main(String[] args){
                if(!(reserve()&&charge()&&ship()))System.out.println("compensate");
                else System.out.println("saga completed");
            }
        }
    """),
    "cqrs": source("""
        import java.util.*;
        class Main {
            static Map<String,String> writeStore=new HashMap<>();
            static List<String> readModel=new ArrayList<>();
            static void place(String id){writeStore.put(id,"created");readModel.add(id+":New order");}
            public static void main(String[] args){place("O1");System.out.println(writeStore+" "+readModel);}
        }
    """),
    "event_sourcing": source("""
        import java.util.*;
        class Main {
            public static void main(String[] args){
                List<String> events=List.of("OrderCreated","OrderPaid");
                String state="";
                for(String event:events)if(event.equals("OrderCreated"))state="created";else if(event.equals("OrderPaid"))state="paid";
                System.out.println(state);
            }
        }
    """),
    "idempotent_consumer": source("""
        import java.util.*;
        class Main {
            static Set<String> processed=new HashSet<>();
            static String consume(String messageId){if(!processed.add(messageId))return "duplicate skipped";return "applied";}
            public static void main(String[] args){System.out.println(consume("M1"));System.out.println(consume("M1"));}
        }
    """),
    "circuit_breaker": source("""
        import java.util.concurrent.Callable;
        class Main {
            static class Breaker {
                int failures,threshold=2;
                String call(Callable<String> operation){
                    if(failures>=threshold)return "circuit open: fast fail";
                    try{return operation.call();}catch(Exception e){failures++;return "failure recorded";}
                }
            }
            public static void main(String[] args){Breaker b=new Breaker();Callable<String> bad=()->{throw new Exception();};
                System.out.println(b.call(bad));System.out.println(b.call(bad));System.out.println(b.call(()->"no call"));}
        }
    """),
    "retry_backoff": source("""
        import java.util.*;
        class Main {
            static int attempts;
            static String operation(){if(++attempts<3)throw new RuntimeException("temporary");return "ok";}
            static String retry(){for(int attempt=0;attempt<4;attempt++){try{return operation();}
                catch(RuntimeException e){System.out.println("retry "+(attempt+1)+", backoff "+(1<<attempt));}}
                throw new RuntimeException("budget exhausted");}
            public static void main(String[] args){System.out.println(retry());}
        }
    """),
    "timeout": source("""
        class Main {
            static String call(long timeoutMs){long started=System.nanoTime();String result="quick";
                long elapsed=(System.nanoTime()-started)/1_000_000;if(elapsed>timeoutMs)throw new RuntimeException("deadline exceeded");return result;}
            public static void main(String[] args){System.out.println(call(100));}
        }
    """),
    "bulkhead": source("""
        import java.util.concurrent.*;
        class Main {
            public static void main(String[] args)throws Exception{
                ExecutorService orders=Executors.newFixedThreadPool(2);
                ExecutorService reports=Executors.newSingleThreadExecutor();
                System.out.println(orders.submit(()->"order work").get());
                System.out.println(reports.submit(()->"report work").get());
                orders.shutdown();reports.shutdown();
            }
        }
    """),
    "rate_limiting": source("""
        class Main {
            static class Bucket {double tokens=2,last=System.nanoTime();boolean allow(){
                double now=System.nanoTime();tokens=Math.min(2,tokens+(now-last)/1_000_000_000.0*.1);last=now;
                if(tokens<1)return false;tokens--;return true;}}
            public static void main(String[] args){Bucket bucket=new Bucket();
                System.out.println(bucket.allow()+" "+bucket.allow()+" "+bucket.allow());}
        }
    """),
    "idempotency": source("""
        import java.util.*;
        class Main {
            static Map<String,String> results=new HashMap<>();
            static String place(String key){return results.computeIfAbsent(key,k->"O-"+(results.size()+1));}
            public static void main(String[] args){System.out.println(place("K1"));System.out.println(place("K1"));}
        }
    """),
    "service_discovery": source("""
        import java.util.*;
        class Main {
            public static void main(String[] args){
                Map<String,List<String>> registry=Map.of("order-service",List.of("10.0.0.10:8080","10.0.0.11:8080"));
                System.out.println(registry.get("order-service").get(0));
            }
        }
    """),
    "sidecar": source("""
        class Main {
            static class Business {String handle(String value){return value.toUpperCase();}}
            static class Sidecar {String invoke(Business service,String value){
                System.out.println("trace started");String result=service.handle(value);System.out.println("trace ended");return result;}}
            public static void main(String[] args){System.out.println(new Sidecar().invoke(new Business(),"order"));}
        }
    """),
    "external_config": source("""
        import java.util.*;
        class Main {
            public static void main(String[] args){
                int timeout=Integer.parseInt(Optional.ofNullable(System.getenv("SERVICE_TIMEOUT_MS")).orElse("500"));
                String endpoint=Optional.ofNullable(System.getenv("SERVICE_ENDPOINT")).orElse("http://local");
                System.out.println(timeout+" "+endpoint);
            }
        }
    """),
    "blue_green_canary": source("""
        class Main {
            static String route(String userId){int bucket=Math.abs(userId.hashCode())%100;return bucket<10?"candidate":"stable";}
            public static void main(String[] args){System.out.println(route("user-1"));System.out.println(route("user-99"));}
        }
    """),
    "distributed_tracing": source("""
        import java.util.*;
        class Main {
            public static void main(String[] args){
                String traceId=UUID.randomUUID().toString();
                System.out.println(Map.of("traceId",traceId,"span","gateway"));
                System.out.println(Map.of("traceId",traceId,"span","orders"));
            }
        }
    """),
    "health_check": source("""
        import java.util.*;
        class Main {
            static boolean databaseReady=true;
            public static void main(String[] args){
                System.out.println(Map.of("liveness","alive"));
                System.out.println(Map.of("readiness",databaseReady?"ready":"not_ready"));
            }
        }
    """),
    "centralized_auth": source("""
        import java.util.*;
        class Main {
            static String authorize(String subject,Set<String> scopes,String required){
                return scopes.contains(required)?"authorized "+subject:"forbidden";
            }
            public static void main(String[] args){System.out.println(authorize("user-1",Set.of("orders:read"),"orders:read"));}
        }
    """),
    "cache_aside": source("""
        import java.util.*;
        class Main {
            static Map<String,String> cache=new HashMap<>(),database=Map.of("P1","Book");
            static String product(String id){if(cache.containsKey(id))return "cache "+cache.get(id);String value=database.get(id);cache.put(id,value);return "database "+value;}
            public static void main(String[] args){System.out.println(product("P1"));System.out.println(product("P1"));}
        }
    """),
}


def java_snippet(pattern_id: str) -> str:
    try:
        return JAVA_SNIPPETS[pattern_id]
    except KeyError as exc:
        raise ValueError(f"No Java snippet for {pattern_id!r}") from exc
