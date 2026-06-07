docker build --provenance=false -t swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/pyspark:v11 .
docker push swr.cn-southwest-2.myhuaweicloud.com/cloud-computing/pyspark:v11

kubectl delete sparkapplication pyspark-analysis -n default --ignore-not-found
kubectl apply -f sparkapplication.yaml -n default
kubectl get pods -n default -w

kubectl logs pyspark-analysis-driver -n default